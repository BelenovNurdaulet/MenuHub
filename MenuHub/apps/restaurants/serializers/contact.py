from rest_framework import serializers

from ..models import RestaurantContact


class ContactResponse(serializers.ModelSerializer):
    class Meta:
        model = RestaurantContact
        fields = ['id', 'type', 'value', 'description', 'sort_order']
        read_only_fields = ['id']


class ContactCreateRequest(serializers.ModelSerializer):
    class Meta:
        model = RestaurantContact
        fields = ['type', 'value', 'description', 'sort_order']


class ContactUpdateRequest(serializers.ModelSerializer):
    class Meta:
        model = RestaurantContact
        fields = ['type', 'value', 'description', 'sort_order']
