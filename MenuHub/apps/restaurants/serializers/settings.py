from rest_framework import serializers

from ..models import RestaurantSettings

LANG_FIELDS = ['is_russian_enabled', 'is_kazakh_enabled', 'is_english_enabled']


class SettingsResponse(serializers.ModelSerializer):
    class Meta:
        model = RestaurantSettings
        fields = [*LANG_FIELDS, 'service_charge_percent']


class SettingsUpdateRequest(serializers.ModelSerializer):
    class Meta:
        model = RestaurantSettings
        fields = [*LANG_FIELDS, 'service_charge_percent']
