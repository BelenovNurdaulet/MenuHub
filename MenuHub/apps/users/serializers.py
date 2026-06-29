from rest_framework import serializers

from .models import User


class UserListResponse(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'role', 'is_active']
        read_only_fields = ['id']


class UserResponse(serializers.ModelSerializer):
    restaurant_slug = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            'id', 'username', 'first_name', 'last_name',
            'role', 'is_active', 'restaurant_slug',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'restaurant_slug', 'created_at', 'updated_at']

    def get_restaurant_slug(self, obj):
        if obj.restaurant_id:
            return obj.restaurant.slug
        return None


class UserCreateRequest(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)
    first_name = serializers.CharField(required=False, default='')
    last_name = serializers.CharField(required=False, default='')

    class Meta:
        model = User
        fields = ['username', 'password', 'first_name', 'last_name', 'role']

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class UserUpdateRequest(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'role', 'is_active']


class SetPasswordRequest(serializers.Serializer):
    password = serializers.CharField(min_length=8, write_only=True)
