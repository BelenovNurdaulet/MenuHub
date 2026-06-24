from rest_framework import serializers


class LoginRequest(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)


class DetailResponse(serializers.Serializer):
    detail = serializers.CharField()
