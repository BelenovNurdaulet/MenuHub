from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from MenuHub.core.cache.public import refresh_restaurant_public_cache
from MenuHub.core.http.permissions import IsAdmin
from ..models import RestaurantSettings
from ..schemas import get_schema, patch_schema
from ..serializers import SettingsResponse, SettingsUpdateRequest
from .working_hours import ensure_working_hours
from .social_link import ensure_social_links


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
    def get(self, request, restaurant_id=None):
        restaurant, err = self._get_restaurant(request)
        if err:
            return err
        settings, _ = RestaurantSettings.objects.get_or_create(restaurant=restaurant)
        ensure_working_hours(restaurant)
        ensure_social_links(restaurant)
        return Response(SettingsResponse(settings, context={'request': request}).data)

    @patch_schema
    def patch(self, request, restaurant_id=None):
        restaurant, err = self._get_restaurant(request)
        if err:
            return err
        settings, _ = RestaurantSettings.objects.get_or_create(restaurant=restaurant)
        serializer = SettingsUpdateRequest(settings, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        refresh_restaurant_public_cache(restaurant)
        return Response(
            SettingsResponse(serializer.instance, context={'request': request}).data
        )
