from rest_framework import serializers

from ..models import TableRequestType


class TableRequestTypeShortResponse(serializers.ModelSerializer):
    class Meta:
        model = TableRequestType
        fields = ['code', 'name']


class TableRequestTypeResponse(serializers.ModelSerializer):
    class Meta:
        model = TableRequestType
        fields = ['id', 'code', 'name', 'is_active']
        read_only_fields = ['id']


class TableRequestTypeCreateRequest(serializers.ModelSerializer):
    class Meta:
        model = TableRequestType
        fields = ['code', 'name']


class TableRequestTypeUpdateRequest(serializers.ModelSerializer):
    class Meta:
        model = TableRequestType
        fields = ['name', 'is_active']
