from rest_framework import serializers

from ..models import Table


class TableShortResponse(serializers.ModelSerializer):
    class Meta:
        model = Table
        fields = ['id', 'number']


class TableListResponse(serializers.ModelSerializer):
    class Meta:
        model = Table
        fields = ['id', 'number', 'token', 'is_active']
        read_only_fields = ['id', 'token']


class TableResponse(serializers.ModelSerializer):
    class Meta:
        model = Table
        fields = ['id', 'number', 'token', 'is_active', 'created_at', 'updated_at']
        read_only_fields = ['id', 'token', 'created_at', 'updated_at']


class TableCreateRequest(serializers.ModelSerializer):
    class Meta:
        model = Table
        fields = ['number']


class TableUpdateRequest(serializers.ModelSerializer):
    class Meta:
        model = Table
        fields = ['number', 'is_active']
