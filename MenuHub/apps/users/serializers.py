from rest_framework import serializers

from .models import User


def is_first_superadmin(user):
    first = User.objects.filter(role=User.Role.SUPERADMIN).order_by('id').first()
    return first is not None and first.pk == user.pk

def validate_role_assignment(role, request):
    if request is None:
        return role
    user = request.user
    if user.is_superuser or user.role == User.Role.SUPERADMIN:
        return role
    if role == User.Role.SUPERADMIN:
        raise serializers.ValidationError('Недостаточно прав для назначения этой роли.')
    return role


class UserListResponse(serializers.ModelSerializer):
    restaurant_id = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'role', 'is_active', 'restaurant_id']
        read_only_fields = ['id', 'restaurant_id']

    def get_restaurant_id(self, obj):
        return obj.restaurant_id


class UserResponse(serializers.ModelSerializer):
    restaurant_slug = serializers.SerializerMethodField()
    restaurant_id = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            'id', 'username', 'first_name', 'last_name',
            'role', 'is_active', 'restaurant_slug', 'restaurant_id',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'restaurant_slug', 'restaurant_id', 'created_at', 'updated_at']

    def get_restaurant_slug(self, obj):
        if obj.restaurant_id:
            return obj.restaurant.slug
        return None

    def get_restaurant_id(self, obj):
        return obj.restaurant_id


class UserCreateRequest(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)
    first_name = serializers.CharField(required=False, default='')
    last_name = serializers.CharField(required=False, default='')

    class Meta:
        model = User
        fields = ['username', 'password', 'first_name', 'last_name', 'role']

    def validate_role(self, value):
        return validate_role_assignment(value, self.context.get('request'))

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class UserUpdateRequest(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'role', 'is_active']

    def validate_role(self, value):
        if self.instance is not None and self.instance.role == value:
            return value
        if self.instance is not None and is_first_superadmin(self.instance):
            raise serializers.ValidationError('Нельзя изменить роль первого суперадмина.')
        return validate_role_assignment(value, self.context.get('request'))

    def validate_is_active(self, value):
        if value is False and self.instance is not None and is_first_superadmin(self.instance):
            raise serializers.ValidationError('Нельзя деактивировать первого суперадмина.')
        return value


class SetPasswordRequest(serializers.Serializer):
    password = serializers.CharField(min_length=8, write_only=True)


class BulkUserIdsRequest(serializers.Serializer):
    ids = serializers.ListField(child=serializers.IntegerField(), allow_empty=False)


class BulkUserStatusRequest(BulkUserIdsRequest):
    is_active = serializers.BooleanField()


class BulkDeleteResponse(serializers.Serializer):
    deleted_ids = serializers.ListField(child=serializers.IntegerField())
    skipped_ids = serializers.ListField(child=serializers.IntegerField())


class BulkStatusResponse(serializers.Serializer):
    updated_ids = serializers.ListField(child=serializers.IntegerField())
    skipped_ids = serializers.ListField(child=serializers.IntegerField())
