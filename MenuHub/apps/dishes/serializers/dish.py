from rest_framework import serializers

from MenuHub.apps.categories.models import Category
from MenuHub.core.i18n.lang import localized
from MenuHub.apps.categories.serializers import CategoryShortResponse
from ..models import Dish, Tag
from .variant import DishVariantListResponse, DishVariantResponse

NAME_LANG_FIELDS = ['name_ru', 'name_kz', 'name_en']
DESCRIPTION_LANG_FIELDS = ['description_ru', 'description_kz', 'description_en']
NUTRITION_FIELDS = ['calories', 'proteins', 'fats', 'carbohydrates', 'weight']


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

    def get_name(self, obj):
        return localized(obj, 'name', self.context.get('lang', 'ru'))

    class Meta:
        model = Dish
        fields = [
            'id', 'name', 'image', 'categories', 'price',
            *NUTRITION_FIELDS, 'tags', 'is_active', 'is_available',
            'has_variants', 'sort_order', 'variants',
        ]
        read_only_fields = ['id']


class DishResponse(serializers.ModelSerializer):
    categories = CategoryShortResponse(many=True, read_only=True)
    variants = DishVariantResponse(many=True, read_only=True)
    tags = serializers.SlugRelatedField(many=True, slug_field='slug', read_only=True)

    class Meta:
        model = Dish
        fields = [
            'id', *NAME_LANG_FIELDS, *DESCRIPTION_LANG_FIELDS,
            'image', 'categories', 'price', *NUTRITION_FIELDS,
            'tags', 'is_active', 'is_available', 'has_variants', 'sort_order',
            'variants', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class DishCreateRequest(serializers.ModelSerializer):
    tags = serializers.SlugRelatedField(
        many=True,
        slug_field='slug',
        queryset=Tag.objects.all(),
        required=False,
    )

    class Meta:
        model = Dish
        fields = [
            *NAME_LANG_FIELDS, *DESCRIPTION_LANG_FIELDS,
            'image', 'categories', 'price', *NUTRITION_FIELDS,
            'tags', 'is_active', 'is_available', 'has_variants', 'sort_order',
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


class DishUpdateRequest(serializers.ModelSerializer):
    tags = serializers.SlugRelatedField(
        many=True,
        slug_field='slug',
        queryset=Tag.objects.all(),
        required=False,
    )

    class Meta:
        model = Dish
        fields = [
            *NAME_LANG_FIELDS, *DESCRIPTION_LANG_FIELDS,
            'image', 'categories', 'price', *NUTRITION_FIELDS,
            'tags', 'is_active', 'is_available', 'has_variants', 'sort_order',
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
