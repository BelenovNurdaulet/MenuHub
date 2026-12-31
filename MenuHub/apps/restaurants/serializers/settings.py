from rest_framework import serializers

from MenuHub.core.http.permissions import is_restaurant_staff
from ..models import RestaurantSettings
from .working_hours import WorkingHoursResponse
from .social_link import SocialLinkResponse, ordered_social_links

LANG_FIELDS = ['is_russian_enabled', 'is_kazakh_enabled', 'is_english_enabled']
ADDRESS_FIELDS = ['address_ru', 'address_kz', 'address_en']
DESCRIPTION_FIELDS = ['description_ru', 'description_kz', 'description_en']
WIFI_FIELDS = ['wifi_name', 'wifi_password']
MENU_DISPLAY_FIELDS = ['menu_display_mode', 'is_grid_masonry_enabled', 'is_list_mixing_enabled']

SCALAR_FIELDS = [
    *LANG_FIELDS,
    'service_charge_percent',
    'require_service_charge_consent',
    'logo',
    'city',
    *ADDRESS_FIELDS,
    *DESCRIPTION_FIELDS,
    *WIFI_FIELDS,
    *MENU_DISPLAY_FIELDS,
    'age_restriction',
]


class SettingsResponse(serializers.ModelSerializer):
    working_hours = serializers.SerializerMethodField()
    social_links = serializers.SerializerMethodField()

    def get_working_hours(self, obj):
        items = obj.restaurant.working_hours.order_by('weekday')
        return WorkingHoursResponse(items, many=True).data

    def get_social_links(self, obj):
        return SocialLinkResponse(ordered_social_links(obj.restaurant), many=True).data

    def to_representation(self, instance):
        data = super().to_representation(instance)
        # GET настроек открыт всем (AllowAny), поэтому Wi-Fi отдаём только сотрудникам
        # этого ресторана — в публичном payload'е его нет по той же причине.
        request = self.context.get('request')
        if request is None or not is_restaurant_staff(request.user, instance.restaurant):
            for field in WIFI_FIELDS:
                data.pop(field, None)
        return data

    class Meta:
        model = RestaurantSettings
        fields = [*SCALAR_FIELDS, 'working_hours', 'social_links']


class SettingsUpdateRequest(serializers.ModelSerializer):
    class Meta:
        model = RestaurantSettings
        fields = SCALAR_FIELDS
