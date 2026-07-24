from rest_framework import serializers

from ..models import Table, TableGroup
from .table_group import TableGroupShortResponse


class TableShortResponse(serializers.ModelSerializer):
    class Meta:
        model = Table
        fields = ['id', 'number']


class TableListResponse(serializers.ModelSerializer):
    group = TableGroupShortResponse(read_only=True)

    class Meta:
        model = Table
        fields = ['id', 'number', 'token', 'is_active', 'group']
        read_only_fields = ['id', 'token']


class TableResponse(serializers.ModelSerializer):
    group = TableGroupShortResponse(read_only=True)

    class Meta:
        model = Table
        fields = ['id', 'number', 'token', 'is_active', 'group', 'created_at', 'updated_at']
        read_only_fields = ['id', 'token', 'created_at', 'updated_at']


class TableCreateRequest(serializers.ModelSerializer):
    class Meta:
        model = Table
        fields = ['id', 'number', 'group']
        read_only_fields = ['id']

    def get_fields(self):
        fields = super().get_fields()
        request = self.context.get('request')
        restaurant = getattr(request, 'restaurant', None) if request else None
        if restaurant is not None:
            fields['group'].queryset = TableGroup.objects.filter(restaurant=restaurant)
        return fields


class TableUpdateRequest(serializers.ModelSerializer):
    class Meta:
        model = Table
        fields = ['id', 'number', 'is_active', 'group']
        read_only_fields = ['id']

    def get_fields(self):
        fields = super().get_fields()
        request = self.context.get('request')
        restaurant = getattr(request, 'restaurant', None) if request else None
        if restaurant is not None:
            fields['group'].queryset = TableGroup.objects.filter(restaurant=restaurant)
        return fields
