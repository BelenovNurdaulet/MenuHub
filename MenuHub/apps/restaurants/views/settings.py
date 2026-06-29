from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from MenuHub.core.http.permissions import IsAdmin
from ..models import RestaurantSettings
from ..schemas import get_schema, patch_schema
from ..serializers import SettingsResponse, SettingsUpdateRequest


class RestaurantSettingsView(APIView):

    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsAdmin()]

    def _get_restaurant(self, request):
        restaurant = getattr(request, 'restaurant', None)
        if restaurant is None:
            return None, Response(
                {'detail': 'Ресторан не определён.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return restaurant, None

    @get_schema
    def get(self, request):
        restaurant, err = self._get_restaurant(request)
        if err:
            return err
        settings, _ = RestaurantSettings.objects.get_or_create(restaurant=restaurant)
        return Response(SettingsResponse(settings).data)

    @patch_schema
    def patch(self, request):
        restaurant, err = self._get_restaurant(request)
        if err:
            return err
        settings, _ = RestaurantSettings.objects.get_or_create(restaurant=restaurant)
        serializer = SettingsUpdateRequest(settings, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(SettingsResponse(serializer.instance).data)