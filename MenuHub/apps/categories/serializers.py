from rest_framework import serializers

from MenuHub.core.i18n.lang import localized
from MenuHub.apps.menus.models import Menu
from MenuHub.apps.menus.serializers import MenuShortResponse
from .models import Category

LANG_FIELDS = ['name_ru', 'name_kz', 'name_en']


class CategoryShortResponse(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()

    def get_name(self, obj):
        return localized(obj, 'name', self.context.get('lang', 'ru'))

    class Meta:
        model = Category
        fields = ['id', 'name']


class CategoryListResponse(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()
    menu = MenuShortResponse(read_only=True)

    def get_name(self, obj):
        return localized(obj, 'name', self.context.get('lang', 'ru'))

    class Meta:
        model = Category
        fields = ['id', 'name', 'is_active', 'menu', 'sort_order']
        read_only_fields = ['id']


class CategoryResponse(serializers.ModelSerializer):
    menu = MenuShortResponse(read_only=True)

    class Meta:
        model = Category
        fields = ['id', *LANG_FIELDS, 'is_active', 'menu', 'sort_order', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class CategoryCreateRequest(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', *LANG_FIELDS, 'is_active', 'menu', 'sort_order']
        read_only_fields = ['id']

    def get_fields(self):
        fields = super().get_fields()
        request = self.context.get('request')
        restaurant = getattr(request, 'restaurant', None) if request else None
        if restaurant is not None:
            fields['menu'].queryset = Menu.objects.filter(restaurant=restaurant)
        return fields


class CategoryUpdateRequest(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = [*LANG_FIELDS, 'is_active', 'menu', 'sort_order']

    def get_fields(self):
        fields = super().get_fields()
        request = self.context.get('request')
        restaurant = getattr(request, 'restaurant', None) if request else None
        if restaurant is not None:
            fields['menu'].queryset = Menu.objects.filter(restaurant=restaurant)
        return fields
