from rest_framework import serializers

from .models import Table, TableRequest, TableRequestType


# ── Nested (short) ────────────────────────────────────────────────────────────

class TableShortResponse(serializers.ModelSerializer):
    class Meta:
        model = Table
        fields = ['id', 'number']


class TableRequestTypeShortResponse(serializers.ModelSerializer):
    class Meta:
        model = TableRequestType
        fields = ['code', 'name']


# ── Table ─────────────────────────────────────────────────────────────────────

class TableResponse(serializers.ModelSerializer):
    class Meta:
        model = Table
        fields = ['id', 'number', 'token', 'is_active']
        read_only_fields = ['id', 'token']


class TableCreateRequest(serializers.ModelSerializer):
    class Meta:
        model = Table
        fields = ['number']


class TableUpdateRequest(serializers.ModelSerializer):
    class Meta:
        model = Table
        fields = ['number', 'is_active']


# ── TableRequestType ──────────────────────────────────────────────────────────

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


# ── TableRequest ──────────────────────────────────────────────────────────────

class TableRequestResponse(serializers.ModelSerializer):
    table = TableShortResponse(read_only=True)
    request_type = TableRequestTypeShortResponse(read_only=True)

    class Meta:
        model = TableRequest
        fields = ['id', 'table', 'request_type', 'status', 'comment', 'created_at', 'updated_at']


class TableRequestCreateRequest(serializers.Serializer):
    token = serializers.CharField()
    type_code = serializers.CharField()
    comment = serializers.CharField(required=False, default='', max_length=500)


class TableRequestUpdateRequest(serializers.Serializer):
    status = serializers.ChoiceField(choices=TableRequest.Status.choices)


# ── Shared ────────────────────────────────────────────────────────────────────

class DetailResponse(serializers.Serializer):
    detail = serializers.CharField()
