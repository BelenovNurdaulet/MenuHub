from rest_framework import serializers

from .models import Category
from MenuHub.apps.menus.serializers import MenuShortResponse


class CategoryShortResponse(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name']


class CategoryResponse(serializers.ModelSerializer):
    menu = MenuShortResponse(read_only=True)

    class Meta:
        model = Category
        fields = ['id', 'name', 'is_active', 'menu']
        read_only_fields = ['id']


class CategoryCreateRequest(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['name', 'is_active', 'menu']


class CategoryUpdateRequest(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['name', 'is_active', 'menu']
