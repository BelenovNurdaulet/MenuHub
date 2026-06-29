from rest_framework import serializers

from MenuHub.core.i18n.lang import localized
from MenuHub.apps.categories.models import Category
from MenuHub.apps.categories.serializers import CategoryShortResponse
from MenuHub.apps.dishes.models import Dish
from MenuHub.apps.dishes.serializers import DishShortResponse
from .models import Promotion

TITLE_LANG_FIELDS = ['title_ru', 'title_kz', 'title_en']
DESCRIPTION_LANG_FIELDS = ['description_ru', 'description_kz', 'description_en']


class PromotionListResponse(serializers.ModelSerializer):
    title = serializers.SerializerMethodField()
    dishes = DishShortResponse(many=True, read_only=True)
    categories = CategoryShortResponse(many=True, read_only=True)
    is_currently_active = serializers.BooleanField(read_only=True)

    def get_title(self, obj):
        return localized(obj, 'title', self.context.get('lang', 'ru'))

    class Meta:
        model = Promotion
        fields = [
            'id', 'title', 'image', 'discount_type', 'discount_value',
            'dishes', 'categories',
            'start_date', 'end_date', 'is_active', 'is_currently_active',
        ]
        read_only_fields = ['id', 'is_currently_active']


class PromotionResponse(serializers.ModelSerializer):
    dishes = DishShortResponse(many=True, read_only=True)
    categories = CategoryShortResponse(many=True, read_only=True)
    is_currently_active = serializers.BooleanField(read_only=True)

    class Meta:
        model = Promotion
        fields = [
            'id', *TITLE_LANG_FIELDS, *DESCRIPTION_LANG_FIELDS,
            'image', 'discount_type', 'discount_value',
            'dishes', 'categories',
            'start_date', 'end_date', 'is_active', 'is_currently_active',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'is_currently_active', 'created_at', 'updated_at']


class PromotionCreateRequest(serializers.ModelSerializer):
    class Meta:
        model = Promotion
        fields = [
            *TITLE_LANG_FIELDS, *DESCRIPTION_LANG_FIELDS,
            'image', 'discount_type', 'discount_value',
            'dishes', 'categories',
            'start_date', 'end_date', 'is_active',
        ]

    def get_fields(self):
        fields = super().get_fields()
        request = self.context.get('request')
        restaurant = getattr(request, 'restaurant', None) if request else None
        if restaurant is not None:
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


class PromotionUpdateRequest(serializers.ModelSerializer):
    class Meta:
        model = Promotion
        fields = [
            *TITLE_LANG_FIELDS, *DESCRIPTION_LANG_FIELDS,
            'image', 'discount_type', 'discount_value',
            'dishes', 'categories',
            'start_date', 'end_date', 'is_active',
        ]

    def get_fields(self):
        fields = super().get_fields()
        request = self.context.get('request')
        restaurant = getattr(request, 'restaurant', None) if request else None
        if restaurant is not None:
            fields['dishes'].child_relation.queryset = Dish.objects.filter(restaurant=restaurant)
            fields['categories'].child_relation.queryset = Category.objects.filter(
                menu__restaurant=restaurant
            )
        return fields

    def validate(self, attrs):
        instance = self.instance
        discount_type = attrs.get('discount_type', instance.discount_type if instance else Promotion.DiscountType.INFO)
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
