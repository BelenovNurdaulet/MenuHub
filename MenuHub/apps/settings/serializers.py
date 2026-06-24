from rest_framework import serializers

from .models import Settings


class SettingsResponse(serializers.ModelSerializer):
    class Meta:
        model = Settings
        fields = ['is_russian_enabled', 'is_kazakh_enabled', 'is_english_enabled']


class SettingsUpdateRequest(serializers.ModelSerializer):
    class Meta:
        model = Settings
        fields = ['is_russian_enabled', 'is_kazakh_enabled', 'is_english_enabled']
