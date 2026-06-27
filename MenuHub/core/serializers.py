from rest_framework import serializers


class DetailResponse(serializers.Serializer):
    detail = serializers.CharField()
