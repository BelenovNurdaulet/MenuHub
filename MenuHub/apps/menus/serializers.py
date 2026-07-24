from rest_framework import serializers

from MenuHub.core.i18n.lang import localized
from .models import Menu

LANG_FIELDS = ['name_ru', 'name_kz', 'name_en']
DESCRIPTION_LANG_FIELDS = ['description_ru', 'description_kz', 'description_en']


class MenuShortResponse(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()

    def get_name(self, obj):
        return localized(obj, 'name', self.context.get('lang', 'ru'))

    class Meta:
        model = Menu
        fields = ['id', 'name']


class MenuListResponse(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()
    is_currently_active = serializers.BooleanField(read_only=True)

    def get_name(self, obj):
        return localized(obj, 'name', self.context.get('lang', 'ru'))

    class Meta:
        model = Menu
        fields = [
            'id', 'name', 'image', 'is_active',
            'start_date', 'end_date', 'sort_order', 'is_currently_active',
        ]
        read_only_fields = ['id', 'is_currently_active']


class MenuResponse(serializers.ModelSerializer):
    is_currently_active = serializers.BooleanField(read_only=True)

    class Meta:
        model = Menu
        fields = [
            'id', *LANG_FIELDS, *DESCRIPTION_LANG_FIELDS,
            'image', 'is_active', 'start_date', 'end_date',
            'sort_order', 'is_currently_active',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'is_currently_active', 'created_at', 'updated_at']


DESCRIPTION_MAX_LENGTH = 500


class MenuCreateRequest(serializers.ModelSerializer):
    description_ru = serializers.CharField(
        max_length=DESCRIPTION_MAX_LENGTH, required=False, allow_blank=True,
    )
    description_kz = serializers.CharField(
        max_length=DESCRIPTION_MAX_LENGTH, required=False, allow_blank=True,
    )
    description_en = serializers.CharField(
        max_length=DESCRIPTION_MAX_LENGTH, required=False, allow_blank=True,
    )

    class Meta:
        model = Menu
        fields = [
            'id', *LANG_FIELDS, *DESCRIPTION_LANG_FIELDS,
            'image', 'is_active', 'start_date', 'end_date', 'sort_order',
        ]
        read_only_fields = ['id']

    def validate(self, attrs):
        start_date = attrs.get('start_date')
        end_date = attrs.get('end_date')
        if start_date and end_date and start_date > end_date:
            raise serializers.ValidationError(
                {'end_date': 'Дата окончания не может быть раньше даты начала.'}
            )
        return attrs


class MenuUpdateRequest(serializers.ModelSerializer):
    description_ru = serializers.CharField(
        max_length=DESCRIPTION_MAX_LENGTH, required=False, allow_blank=True,
    )
    description_kz = serializers.CharField(
        max_length=DESCRIPTION_MAX_LENGTH, required=False, allow_blank=True,
    )
    description_en = serializers.CharField(
        max_length=DESCRIPTION_MAX_LENGTH, required=False, allow_blank=True,
    )

    class Meta:
        model = Menu
        fields = [
            *LANG_FIELDS, *DESCRIPTION_LANG_FIELDS,
            'image', 'is_active', 'start_date', 'end_date', 'sort_order',
        ]

    def validate(self, attrs):
        instance = self.instance
        start_date = attrs.get('start_date', instance.start_date if instance else None)
        end_date = attrs.get('end_date', instance.end_date if instance else None)
        if start_date and end_date and start_date > end_date:
            raise serializers.ValidationError(
                {'end_date': 'Дата окончания не может быть раньше даты начала.'}
            )
        return attrs
