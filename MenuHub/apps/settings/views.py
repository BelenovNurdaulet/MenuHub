from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from MenuHub.core.http.permissions import IsAdmin
from .models import Settings
from .schemas import get_schema, patch_schema
from .serializers import SettingsResponse, SettingsUpdateRequest


class SettingsView(APIView):

    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsAdmin()]

    @get_schema
    def get(self, request):
        settings, _ = Settings.objects.get_or_create(pk=1)
        return Response(SettingsResponse(settings).data)

    @patch_schema
    def patch(self, request):
        settings, _ = Settings.objects.get_or_create(pk=1)
        serializer = SettingsUpdateRequest(settings, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(SettingsResponse(serializer.instance).data)
