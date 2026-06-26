from rest_framework import serializers

from MenuHub.apps.categories.serializers import CategoryShortResponse
from .models import Dish, DishVariant

NUTRITION_FIELDS = ['calories', 'proteins', 'fats', 'carbohydrates', 'weight']


class DishVariantResponse(serializers.ModelSerializer):
    class Meta:
        model = DishVariant
        fields = ['id', 'name', 'price', *NUTRITION_FIELDS, 'is_available', 'sort_order']


class DishVariantCreateRequest(serializers.ModelSerializer):
    class Meta:
        model = DishVariant
        fields = ['dish', 'name', 'price', *NUTRITION_FIELDS, 'is_available', 'sort_order']


class DishVariantUpdateRequest(serializers.ModelSerializer):
    class Meta:
        model = DishVariant
        fields = ['name', 'price', *NUTRITION_FIELDS, 'is_available', 'sort_order']


class DishShortResponse(serializers.ModelSerializer):
    class Meta:
        model = Dish
        fields = ['id', 'name', 'price']


class DishResponse(serializers.ModelSerializer):
    categories = CategoryShortResponse(many=True, read_only=True)
    variants = DishVariantResponse(many=True, read_only=True)

    class Meta:
        model = Dish
        fields = [
            'id', 'name', 'description', 'image', 'categories',
            'price', *NUTRITION_FIELDS,
            'is_active', 'is_available', 'has_variants', 'sort_order', 'variants',
        ]
        read_only_fields = ['id']


class DishCreateRequest(serializers.ModelSerializer):
    class Meta:
        model = Dish
        fields = [
            'name', 'description', 'image', 'categories',
            'price', *NUTRITION_FIELDS,
            'is_active', 'is_available', 'has_variants', 'sort_order',
        ]


class DishUpdateRequest(serializers.ModelSerializer):
    class Meta:
        model = Dish
        fields = [
            'name', 'description', 'image', 'categories',
            'price', *NUTRITION_FIELDS,
            'is_active', 'is_available', 'has_variants', 'sort_order',
        ]
