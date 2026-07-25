from rest_framework import serializers

from MenuHub.core.i18n.lang import localized
from MenuHub.apps.categories.models import Category
from MenuHub.apps.categories.serializers import CategoryShortResponse
from MenuHub.apps.dishes.models import Dish
from MenuHub.apps.dishes.serializers import DishShortResponse
from .models import Promotion, PromotionTarget

TITLE_LANG_FIELDS = ['title_ru', 'title_kz', 'title_en']
DESCRIPTION_LANG_FIELDS = ['description_ru', 'description_kz', 'description_en']


def _targets_to_dishes(promotion) -> list:
    return [t.dish for t in promotion.targets.all() if t.dish_id]


def _targets_to_categories(promotion) -> list:
    return [t.category for t in promotion.targets.all() if t.category_id]


def _sync_targets(promotion, dishes=None, categories=None) -> None:
    """
    Полностью заменяет таргеты переданного вида (только если он передан —
    partial update, не тронувший поле, не должен стирать существующие таргеты).
    """
    if dishes is not None:
        promotion.targets.filter(dish__isnull=False).delete()
        PromotionTarget.objects.bulk_create(
            [PromotionTarget(promotion=promotion, dish=dish) for dish in dishes]
        )
    if categories is not None:
        promotion.targets.filter(category__isnull=False).delete()
        PromotionTarget.objects.bulk_create(
            [PromotionTarget(promotion=promotion, category=category) for category in categories]
        )


class PromotionListResponse(serializers.ModelSerializer):
    title = serializers.SerializerMethodField()
    dishes = serializers.SerializerMethodField()
    categories = serializers.SerializerMethodField()
    is_currently_active = serializers.BooleanField(read_only=True)

    def get_title(self, obj):
        return localized(obj, 'title', self.context.get('lang', 'ru'))

    def get_dishes(self, obj):
        return DishShortResponse(_targets_to_dishes(obj), many=True, context=self.context).data

    def get_categories(self, obj):
        return CategoryShortResponse(_targets_to_categories(obj), many=True, context=self.context).data

    class Meta:
        model = Promotion
        fields = [
            'id', 'title', 'image', 'discount_type', 'discount_value', 'priority',
            'dishes', 'categories',
            'start_date', 'end_date', 'is_active', 'is_currently_active',
        ]
        read_only_fields = ['id', 'is_currently_active']


class PromotionResponse(serializers.ModelSerializer):
    dishes = serializers.SerializerMethodField()
    categories = serializers.SerializerMethodField()
    is_currently_active = serializers.BooleanField(read_only=True)

    def get_dishes(self, obj):
        return DishShortResponse(_targets_to_dishes(obj), many=True, context=self.context).data

    def get_categories(self, obj):
        return CategoryShortResponse(_targets_to_categories(obj), many=True, context=self.context).data

    class Meta:
        model = Promotion
        fields = [
            'id', *TITLE_LANG_FIELDS, *DESCRIPTION_LANG_FIELDS,
            'image', 'discount_type', 'discount_value', 'priority',
            'dishes', 'categories',
            'start_date', 'end_date', 'is_active', 'is_currently_active',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'is_currently_active', 'created_at', 'updated_at']


class PromotionCreateRequest(serializers.ModelSerializer):
    dishes = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Dish.objects.none(), required=False,
    )
    categories = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Category.objects.none(), required=False,
    )

    class Meta:
        model = Promotion
        fields = [
            'id',
            *TITLE_LANG_FIELDS, *DESCRIPTION_LANG_FIELDS,
            'image', 'discount_type', 'discount_value', 'priority',
            'dishes', 'categories',
            'start_date', 'end_date', 'is_active',
        ]
        read_only_fields = ['id']

    def get_fields(self):
        fields = super().get_fields()
        request = self.context.get('request')
        restaurant = getattr(request, 'restaurant', None) if request else None
        if restaurant is not None:
            # dishes/categories объявлены как PrimaryKeyRelatedField(many=True) — DRF's
            # many_init оборачивает их в ManyRelatedField, у которого своего queryset нет,
            # реальный queryset для валидации PK лежит в .child_relation.queryset.
            fields['dishes'].child_relation.queryset = Dish.objects.filter(restaurant=restaurant)
            fields['categories'].child_relation.queryset = Category.objects.filter(
                menu__restaurant=restaurant
            )
        return fields

    def validate(self, attrs):
        discount_type = attrs.get('discount_type', Promotion.DiscountType.INFO)
        discount_value = attrs.get('discount_value')
        if discount_type != Promotion.DiscountType.INFO and not discount_value:
            raise serializers.ValidationError(
                {'discount_value': 'Укажите значение скидки для данного типа акции.'}
            )
        start_date = attrs.get('start_date')
        end_date = attrs.get('end_date')
        if start_date and end_date and start_date > end_date:
            raise serializers.ValidationError(
                {'end_date': 'Дата окончания не может быть раньше даты начала.'}
            )
        return attrs

    def create(self, validated_data):
        dishes = validated_data.pop('dishes', [])
        categories = validated_data.pop('categories', [])
        promotion = super().create(validated_data)
        _sync_targets(promotion, dishes=dishes, categories=categories)
        return promotion

    def to_representation(self, instance):
        ret = super().to_representation(instance)
        ret['dishes'] = [t.dish_id for t in instance.targets.all() if t.dish_id]
        ret['categories'] = [t.category_id for t in instance.targets.all() if t.category_id]
        return ret


class PromotionUpdateRequest(serializers.ModelSerializer):
    dishes = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Dish.objects.none(), required=False,
    )
    categories = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Category.objects.none(), required=False,
    )

    class Meta:
        model = Promotion
        fields = [
            *TITLE_LANG_FIELDS, *DESCRIPTION_LANG_FIELDS,
            'image', 'discount_type', 'discount_value', 'priority',
            'dishes', 'categories',
            'start_date', 'end_date', 'is_active',
        ]

    def get_fields(self):
        fields = super().get_fields()
        request = self.context.get('request')
        restaurant = getattr(request, 'restaurant', None) if request else None
        if restaurant is not None:
            # dishes/categories объявлены как PrimaryKeyRelatedField(many=True) — DRF's
            # many_init оборачивает их в ManyRelatedField, у которого своего queryset нет,
            # реальный queryset для валидации PK лежит в .child_relation.queryset.
            fields['dishes'].child_relation.queryset = Dish.objects.filter(restaurant=restaurant)
            fields['categories'].child_relation.queryset = Category.objects.filter(
                menu__restaurant=restaurant
            )
        return fields

    def validate(self, attrs):
        instance = self.instance
        discount_type = attrs.get(
            'discount_type', instance.discount_type if instance else Promotion.DiscountType.INFO
        )
        discount_value = attrs.get('discount_value', instance.discount_value if instance else None)
        if discount_type != Promotion.DiscountType.INFO and not discount_value:
            raise serializers.ValidationError(
                {'discount_value': 'Укажите значение скидки для данного типа акции.'}
            )
        start_date = attrs.get('start_date', instance.start_date if instance else None)
        end_date = attrs.get('end_date', instance.end_date if instance else None)
        if start_date and end_date and start_date > end_date:
            raise serializers.ValidationError(
                {'end_date': 'Дата окончания не может быть раньше даты начала.'}
            )
        return attrs

    def update(self, instance, validated_data):
        dishes = validated_data.pop('dishes', None)
        categories = validated_data.pop('categories', None)
        instance = super().update(instance, validated_data)
        _sync_targets(instance, dishes=dishes, categories=categories)
        return instance

    def to_representation(self, instance):
        ret = super().to_representation(instance)
        ret['dishes'] = [t.dish_id for t in instance.targets.all() if t.dish_id]
        ret['categories'] = [t.category_id for t in instance.targets.all() if t.category_id]
        return ret
