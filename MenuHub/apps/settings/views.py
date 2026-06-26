from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from MenuHub.permissions import IsAdmin
from MenuHub.serializers import DetailResponse
from .models import Settings
from .serializers import SettingsResponse, SettingsUpdateRequest


class SettingsView(APIView):

    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsAdmin()]

    @extend_schema(
        tags=['Settings'],
        summary='Настройки языков меню',
        responses={200: SettingsResponse},
    )
    def get(self, request):
        settings, _ = Settings.objects.get_or_create(pk=1)
        return Response(SettingsResponse(settings).data)

    @extend_schema(
        tags=['Settings'],
        summary='Обновить настройки языков',
        request=SettingsUpdateRequest,
        responses={
            200: SettingsResponse,
            400: OpenApiResponse(response=DetailResponse, description='Ошибка валидации'),
        },
    )
    def patch(self, request):
        settings, _ = Settings.objects.get_or_create(pk=1)
        serializer = SettingsUpdateRequest(settings, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(SettingsResponse(serializer.instance).data)
