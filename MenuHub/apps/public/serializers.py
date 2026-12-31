"""
Публичный, неавторизованный payload ресторана — потребляется клиентским
(посетительским) приложением, кешируется целиком в Redis (см. core/cache/public.py).

Сознательно НЕ схлопывает *_ru/*_kz/*_en в одно поле через lang query-параметр, как
это делает тенантный API (см. core.i18n.lang.localized) — здесь возвращаются все
языковые варианты сразу. Так кеш общий для всех посетителей независимо от их языка
(один ключ на ресторан вместо трёх), а выбор языка отображения — задача клиента.

DishSchedule (расписание доступности блюда по времени суток) отдаётся как есть (сырые
правила по дням недели) — само решение "доступно ли блюдо прямо сейчас" в payload не
считается и не кешируется, а вычисляется на клиенте от текущего времени в часовом поясе
ресторана (поле timezone профиля), той же схемой, что и часы работы ресторана. Так кеш на несколько
минут не создаёт рассинхрон: правила расписания меняются редко (инвалидация кеша уже
покрывает запись), а "сейчас" пересчитывается на каждый рендер без всякого кеша.
"""
from __future__ import annotations

from django.conf import settings as django_settings
from rest_framework import serializers

from MenuHub.apps.categories.models import Category
from MenuHub.apps.dishes.models import Dish, DishSchedule, DishVariant
from MenuHub.apps.menus.models import Menu
from MenuHub.apps.promotions.models import Promotion
from MenuHub.apps.promotions.services import compute_effective_price, resolve_promotions_for_dishes
from MenuHub.apps.restaurants.models import (
    Restaurant,
    RestaurantContact,
    RestaurantSettings,
    RestaurantSocialLink,
    RestaurantWorkingHours,
)
from MenuHub.apps.restaurants.views.social_link import ensure_social_links
from MenuHub.apps.restaurants.views.working_hours import ensure_working_hours

NAME_LANG_FIELDS = ['name_ru', 'name_kz', 'name_en']
DESCRIPTION_LANG_FIELDS = ['description_ru', 'description_kz', 'description_en']
COMPOSITION_LANG_FIELDS = ['composition_ru', 'composition_kz', 'composition_en']
PRICE_FIELDS = ['price', 'price_unit', 'amount_value', 'amount_unit']
NUTRITION_FIELDS = ['calories', 'proteins', 'fats', 'carbohydrates']


# --- Профиль ресторана -------------------------------------------------------------

class PublicWorkingHoursResponse(serializers.ModelSerializer):
    class Meta:
        model = RestaurantWorkingHours
        fields = ['weekday', 'is_closed', 'opens_at', 'closes_at', 'break_starts_at', 'break_ends_at']


class PublicSocialLinkResponse(serializers.ModelSerializer):
    class Meta:
        model = RestaurantSocialLink
        fields = ['platform', 'url', 'description']


class PublicContactResponse(serializers.ModelSerializer):
    class Meta:
        model = RestaurantContact
        fields = ['type', 'value', 'description']


class PublicSettingsResponse(serializers.ModelSerializer):
    class Meta:
        model = RestaurantSettings
        fields = [
            'logo', 'city',
            *[f'address_{lang}' for lang in ('ru', 'kz', 'en')],
            *DESCRIPTION_LANG_FIELDS,
            'menu_display_mode', 'is_grid_masonry_enabled', 'is_list_mixing_enabled',
            'age_restriction', 'service_charge_percent', 'require_service_charge_consent',
            'is_russian_enabled', 'is_kazakh_enabled', 'is_english_enabled',
        ]
        # wifi_name/wifi_password намеренно не включены — это данные для гостя,
        # физически находящегося в заведении, а не для произвольного посетителя
        # кешированного публичного эндпоинта.


def build_profile_payload(restaurant: Restaurant) -> dict:
    settings, _ = RestaurantSettings.objects.get_or_create(restaurant=restaurant)
    ensure_working_hours(restaurant)
    ensure_social_links(restaurant)

    working_hours = RestaurantWorkingHours.objects.filter(restaurant=restaurant).order_by('weekday')
    social_links = RestaurantSocialLink.objects.filter(restaurant=restaurant).exclude(url='')
    contacts = RestaurantContact.objects.filter(restaurant=restaurant).order_by('sort_order', 'id')

    return {
        'id': restaurant.id,
        'name': restaurant.name,
        'slug': restaurant.slug,
        'timezone': django_settings.TIME_ZONE,
        'settings': PublicSettingsResponse(settings).data,
        'working_hours': PublicWorkingHoursResponse(working_hours, many=True).data,
        'social_links': PublicSocialLinkResponse(social_links, many=True).data,
        'contacts': PublicContactResponse(contacts, many=True).data,
    }


# --- Меню ----------------------------------------------------------------------

def _decimal_str(value) -> str | None:
    # DecimalField внутри обычного ModelSerializer сам приводит значение к строке
    # (coerce_to_string) — здесь payload собирается вручную (dict / SerializerMethodField),
    # так что без явного str() DRF's default JSON encoder отдаёт Decimal как float
    # (потеря точности + непоследовательность с '"price": "18751.00"' у самого блюда).
    return None if value is None else str(value)


def _serialize_promotion(promotion: Promotion | None) -> dict | None:
    if promotion is None:
        return None
    return {
        'id': promotion.id,
        'title_ru': promotion.title_ru,
        'title_kz': promotion.title_kz,
        'title_en': promotion.title_en,
        'discount_type': promotion.discount_type,
        'discount_value': _decimal_str(promotion.discount_value),
    }


class PublicDishVariantResponse(serializers.ModelSerializer):
    effective_price = serializers.SerializerMethodField()

    def get_effective_price(self, obj):
        promotion = self.context.get('promotions_by_dish', {}).get(obj.dish_id)
        return _decimal_str(compute_effective_price(obj, promotion))

    class Meta:
        model = DishVariant
        fields = ['id', *NAME_LANG_FIELDS, *PRICE_FIELDS, 'effective_price', 'sort_order']


class PublicDishScheduleResponse(serializers.ModelSerializer):
    class Meta:
        model = DishSchedule
        fields = ['weekday', 'mode', 'starts_at', 'ends_at']


class PublicDishResponse(serializers.ModelSerializer):
    variants = PublicDishVariantResponse(many=True, read_only=True)
    # Сырые правила по дням недели — источник для entities/restaurant в build_menu_payload()
    # не обеспечивает наличие всех 7 дней (см. DishScheduleView.ensure_dish_schedule,
    # которая наполняет их только когда админ открывает вкладку расписания в форме блюда);
    # отсутствующий день на клиенте трактуется как "без ограничения" — тот же дефолт, что и
    # у отсутствующей строки в модели (Mode.ALL_DAY).
    schedule = PublicDishScheduleResponse(many=True, read_only=True)
    tags = serializers.SlugRelatedField(many=True, slug_field='slug', read_only=True)
    marketing_labels = serializers.SlugRelatedField(many=True, slug_field='slug', read_only=True)
    active_promotion = serializers.SerializerMethodField()
    effective_price = serializers.SerializerMethodField()

    def get_active_promotion(self, obj):
        promotion = self.context.get('promotions_by_dish', {}).get(obj.id)
        return _serialize_promotion(promotion)

    def get_effective_price(self, obj):
        promotion = self.context.get('promotions_by_dish', {}).get(obj.id)
        return _decimal_str(compute_effective_price(obj, promotion))

    class Meta:
        model = Dish
        fields = [
            'id', *NAME_LANG_FIELDS, *DESCRIPTION_LANG_FIELDS, *COMPOSITION_LANG_FIELDS,
            'image', *PRICE_FIELDS, 'effective_price', *NUTRITION_FIELDS,
            'tags', 'marketing_labels',
            'is_available', 'is_recommended', 'is_coming_soon', 'has_variants',
            'sort_order', 'variants', 'active_promotion', 'schedule',
        ]


def build_menu_payload(restaurant: Restaurant) -> dict:
    menus = (
        Menu.objects.filter(restaurant=restaurant, is_active=True)
        .order_by('sort_order', 'name_ru')
    )
    # is_currently_active учитывает ещё и start_date/end_date — фильтруем в Python
    # (не в БД), т.к. это @property, а не queryset-метод (см. Menu.is_currently_active).
    menus = [menu for menu in menus if menu.is_currently_active]

    categories_by_menu: dict[int, list] = {}
    dishes_by_category: dict[int, list] = {}
    all_dishes: list[Dish] = []

    for menu in menus:
        categories = list(
            Category.objects.filter(menu=menu, is_active=True).order_by('sort_order', 'name_ru')
        )
        categories_by_menu[menu.id] = categories
        for category in categories:
            dishes = list(
                Dish.objects.filter(
                    restaurant=restaurant, categories=category, is_active=True,
                )
                .prefetch_related('variants', 'categories', 'tags', 'marketing_labels', 'schedule')
                .order_by('sort_order', 'name_ru')
            )
            dishes_by_category[category.id] = dishes
            all_dishes.extend(dishes)

    promotions_by_dish = resolve_promotions_for_dishes(all_dishes)
    context = {'promotions_by_dish': promotions_by_dish}

    menu_payloads = []
    for menu in menus:
        category_payloads = []
        for category in categories_by_menu[menu.id]:
            dishes = dishes_by_category[category.id]
            category_payloads.append({
                'id': category.id,
                'name_ru': category.name_ru,
                'name_kz': category.name_kz,
                'name_en': category.name_en,
                'sort_order': category.sort_order,
                'dishes': PublicDishResponse(dishes, many=True, context=context).data,
            })
        menu_payloads.append({
            'id': menu.id,
            'name_ru': menu.name_ru,
            'name_kz': menu.name_kz,
            'name_en': menu.name_en,
            'description_ru': menu.description_ru,
            'description_kz': menu.description_kz,
            'description_en': menu.description_en,
            'image': menu.image.url if menu.image else None,
            'sort_order': menu.sort_order,
            'categories': category_payloads,
        })

    active_promotions = Promotion.objects.filter(restaurant=restaurant).currently_active()
    promotions_payload = [
        {
            'id': p.id,
            'title_ru': p.title_ru, 'title_kz': p.title_kz, 'title_en': p.title_en,
            'description_ru': p.description_ru, 'description_kz': p.description_kz,
            'description_en': p.description_en,
            'image': p.image.url if p.image else None,
            'discount_type': p.discount_type,
            'discount_value': _decimal_str(p.discount_value),
        }
        for p in active_promotions
    ]

    return {
        'restaurant': {'id': restaurant.id, 'name': restaurant.name, 'slug': restaurant.slug},
        'menus': menu_payloads,
        'promotions': promotions_payload,
    }
