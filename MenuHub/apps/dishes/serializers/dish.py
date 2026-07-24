from rest_framework import serializers

from MenuHub.apps.categories.models import Category
from MenuHub.core.i18n.lang import localized
from MenuHub.apps.categories.serializers import CategoryShortResponse
from MenuHub.apps.promotions.services import resolve_dish_promotion
from ..models import Dish, MarketingLabel, Tag
from .variant import DishVariantListResponse, DishVariantResponse

NAME_LANG_FIELDS = ['name_ru', 'name_kz', 'name_en']
DESCRIPTION_LANG_FIELDS = ['description_ru', 'description_kz', 'description_en']
COMPOSITION_LANG_FIELDS = ['composition_ru', 'composition_kz', 'composition_en']
PRICE_FIELDS = ['price', 'price_unit', 'amount_value', 'amount_unit']
NUTRITION_FIELDS = ['calories', 'proteins', 'fats', 'carbohydrates']
FLAG_FIELDS = ['is_active', 'is_available', 'is_recommended', 'is_coming_soon', 'has_variants']


def _serialize_active_promotion(promotion, lang: str):
    if promotion is None:
        return None
    return {
        'id': promotion.id,
        'title': localized(promotion, 'title', lang),
        'discount_type': promotion.discount_type,
        'discount_value': promotion.discount_value,
    }


class DishShortResponse(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()

    def get_name(self, obj):
        return localized(obj, 'name', self.context.get('lang', 'ru'))

    class Meta:
        model = Dish
        fields = ['id', 'name', 'price']


class DishListResponse(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()
    categories = CategoryShortResponse(many=True, read_only=True)
    variants = DishVariantListResponse(many=True, read_only=True)
    tags = serializers.SlugRelatedField(many=True, slug_field='slug', read_only=True)
    marketing_labels = serializers.SlugRelatedField(many=True, slug_field='slug', read_only=True)
    active_promotion = serializers.SerializerMethodField()

    def get_name(self, obj):
        return localized(obj, 'name', self.context.get('lang', 'ru'))

    def get_active_promotion(self, obj):
        promotions_by_dish = self.context.get('promotions_by_dish')
        promotion = (
            promotions_by_dish.get(obj.id) if promotions_by_dish is not None
            else resolve_dish_promotion(obj)
        )
        return _serialize_active_promotion(promotion, self.context.get('lang', 'ru'))

    class Meta:
        model = Dish
        fields = [
            'id', 'name', 'image', 'categories', *PRICE_FIELDS, *NUTRITION_FIELDS,
            'tags', 'marketing_labels', *FLAG_FIELDS, 'sort_order', 'variants',
            'active_promotion',
        ]
        read_only_fields = ['id']


class DishResponse(serializers.ModelSerializer):
    categories = CategoryShortResponse(many=True, read_only=True)
    variants = DishVariantResponse(many=True, read_only=True)
    tags = serializers.SlugRelatedField(many=True, slug_field='slug', read_only=True)
    marketing_labels = serializers.SlugRelatedField(many=True, slug_field='slug', read_only=True)
    active_promotion = serializers.SerializerMethodField()

    def get_active_promotion(self, obj):
        promotion = resolve_dish_promotion(obj)
        return _serialize_active_promotion(promotion, self.context.get('lang', 'ru'))

    class Meta:
        model = Dish
        fields = [
            'id', *NAME_LANG_FIELDS, *DESCRIPTION_LANG_FIELDS, *COMPOSITION_LANG_FIELDS,
            'image', 'categories', *PRICE_FIELDS, *NUTRITION_FIELDS,
            'tags', 'marketing_labels', *FLAG_FIELDS, 'sort_order',
            'variants', 'active_promotion', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class DishCreateRequest(serializers.ModelSerializer):
    tags = serializers.SlugRelatedField(
        many=True,
        slug_field='slug',
        queryset=Tag.objects.all(),
        required=False,
    )
    marketing_labels = serializers.SlugRelatedField(
        many=True,
        slug_field='slug',
        queryset=MarketingLabel.objects.all(),
        required=False,
    )

    class Meta:
        model = Dish
        fields = [
            'id', *NAME_LANG_FIELDS, *DESCRIPTION_LANG_FIELDS, *COMPOSITION_LANG_FIELDS,
            'image', 'categories', *PRICE_FIELDS, *NUTRITION_FIELDS,
            'tags', 'marketing_labels', *FLAG_FIELDS, 'sort_order',
        ]
        read_only_fields = ['id']

    def get_fields(self):
        fields = super().get_fields()
        request = self.context.get('request')
        restaurant = getattr(request, 'restaurant', None) if request else None
        if restaurant is not None:
            fields['categories'].child_relation.queryset = Category.objects.filter(
                menu__restaurant=restaurant
            )
        return fields


class DishUpdateRequest(serializers.ModelSerializer):
    tags = serializers.SlugRelatedField(
        many=True,
        slug_field='slug',
        queryset=Tag.objects.all(),
        required=False,
    )
    marketing_labels = serializers.SlugRelatedField(
        many=True,
        slug_field='slug',
        queryset=MarketingLabel.objects.all(),
        required=False,
    )

    class Meta:
        model = Dish
        fields = [
            *NAME_LANG_FIELDS, *DESCRIPTION_LANG_FIELDS, *COMPOSITION_LANG_FIELDS,
            'image', 'categories', *PRICE_FIELDS, *NUTRITION_FIELDS,
            'tags', 'marketing_labels', *FLAG_FIELDS, 'sort_order',
        ]

    def get_fields(self):
        fields = super().get_fields()
        request = self.context.get('request')
        restaurant = getattr(request, 'restaurant', None) if request else None
        if restaurant is not None:
            fields['categories'].child_relation.queryset = Category.objects.filter(
                menu__restaurant=restaurant
            )
        return fields
