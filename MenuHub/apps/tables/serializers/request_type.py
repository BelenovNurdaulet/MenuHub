from rest_framework import serializers

from MenuHub.core.i18n.lang import localized
from ..models import TableRequestType

LANG_FIELDS = ['name_ru', 'name_kz', 'name_en']


class TableRequestTypeShortResponse(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()

    def get_name(self, obj):
        return localized(obj, 'name', self.context.get('lang', 'ru'))

    class Meta:
        model = TableRequestType
        fields = ['code', 'name']


class TableRequestTypeListResponse(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()

    def get_name(self, obj):
        return localized(obj, 'name', self.context.get('lang', 'ru'))

    class Meta:
        model = TableRequestType
        fields = ['id', 'code', 'name', 'is_active']
        read_only_fields = ['id']


class TableRequestTypeResponse(serializers.ModelSerializer):
    class Meta:
        model = TableRequestType
        fields = ['id', 'code', *LANG_FIELDS, 'is_active', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class TableRequestTypeCreateRequest(serializers.ModelSerializer):
    class Meta:
        model = TableRequestType
        fields = ['code', *LANG_FIELDS]


class TableRequestTypeUpdateRequest(serializers.ModelSerializer):
    class Meta:
        model = TableRequestType
        fields = [*LANG_FIELDS, 'is_active']
