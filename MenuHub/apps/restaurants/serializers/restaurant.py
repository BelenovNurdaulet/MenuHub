from rest_framework import serializers

from ..models import Restaurant


class RestaurantListResponse(serializers.ModelSerializer):
    class Meta:
        model = Restaurant
        fields = ['id', 'name', 'slug', 'is_active']
        read_only_fields = ['id']


class RestaurantResponse(serializers.ModelSerializer):
    class Meta:
        model = Restaurant
        fields = ['id', 'name', 'slug', 'description', 'logo', 'is_active', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class RestaurantCreateRequest(serializers.ModelSerializer):
    class Meta:
        model = Restaurant
        fields = ['name', 'slug', 'description', 'logo']


class RestaurantUpdateRequest(serializers.ModelSerializer):
    class Meta:
        model = Restaurant
        fields = ['name', 'slug', 'description', 'logo', 'is_active']
