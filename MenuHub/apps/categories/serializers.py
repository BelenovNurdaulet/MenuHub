from rest_framework import serializers

from MenuHub.apps.menus.serializers import MenuShortResponse
from .models import Category

LANG_FIELDS = ['name_ru', 'name_kz', 'name_en']


class CategoryShortResponse(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', *LANG_FIELDS]


class CategoryListResponse(serializers.ModelSerializer):
    menu = MenuShortResponse(read_only=True)

    class Meta:
        model = Category
        fields = ['id', *LANG_FIELDS, 'is_active', 'menu']
        read_only_fields = ['id']


class CategoryResponse(serializers.ModelSerializer):
    menu = MenuShortResponse(read_only=True)

    class Meta:
        model = Category
        fields = ['id', *LANG_FIELDS, 'is_active', 'menu', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class CategoryCreateRequest(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = [*LANG_FIELDS, 'is_active', 'menu']


class CategoryUpdateRequest(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = [*LANG_FIELDS, 'is_active', 'menu']
