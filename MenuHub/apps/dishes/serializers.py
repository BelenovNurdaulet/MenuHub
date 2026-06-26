from rest_framework import serializers

from MenuHub.apps.categories.serializers import CategoryShortResponse
from .models import Dish, DishVariant

NAME_LANG_FIELDS = ['name_ru', 'name_kz', 'name_en']
DESCRIPTION_LANG_FIELDS = ['description_ru', 'description_kz', 'description_en']
NUTRITION_FIELDS = ['calories', 'proteins', 'fats', 'carbohydrates', 'weight']


class DishVariantResponse(serializers.ModelSerializer):
    class Meta:
        model = DishVariant
        fields = ['id', *NAME_LANG_FIELDS, 'price', *NUTRITION_FIELDS, 'is_available', 'sort_order']


class DishVariantCreateRequest(serializers.ModelSerializer):
    class Meta:
        model = DishVariant
        fields = ['dish', *NAME_LANG_FIELDS, 'price', *NUTRITION_FIELDS, 'is_available', 'sort_order']


class DishVariantUpdateRequest(serializers.ModelSerializer):
    class Meta:
        model = DishVariant
        fields = [*NAME_LANG_FIELDS, 'price', *NUTRITION_FIELDS, 'is_available', 'sort_order']


class DishShortResponse(serializers.ModelSerializer):
    class Meta:
        model = Dish
        fields = ['id', *NAME_LANG_FIELDS, 'price']


class DishResponse(serializers.ModelSerializer):
    categories = CategoryShortResponse(many=True, read_only=True)
    variants = DishVariantResponse(many=True, read_only=True)

    class Meta:
        model = Dish
        fields = [
            'id', *NAME_LANG_FIELDS, *DESCRIPTION_LANG_FIELDS,
            'image', 'categories', 'price', *NUTRITION_FIELDS,
            'is_active', 'is_available', 'has_variants', 'sort_order', 'variants',
        ]
        read_only_fields = ['id']


class DishCreateRequest(serializers.ModelSerializer):
    class Meta:
        model = Dish
        fields = [
            *NAME_LANG_FIELDS, *DESCRIPTION_LANG_FIELDS,
            'image', 'categories', 'price', *NUTRITION_FIELDS,
            'is_active', 'is_available', 'has_variants', 'sort_order',
        ]


class DishUpdateRequest(serializers.ModelSerializer):
    class Meta:
        model = Dish
        fields = [
            *NAME_LANG_FIELDS, *DESCRIPTION_LANG_FIELDS,
            'image', 'categories', 'price', *NUTRITION_FIELDS,
            'is_active', 'is_available', 'has_variants', 'sort_order',
        ]
