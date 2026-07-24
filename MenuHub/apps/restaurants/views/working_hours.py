from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from MenuHub.core.cache.public import refresh_restaurant_public_cache
from MenuHub.core.http.permissions import IsAdmin
from ..models import RestaurantWorkingHours
from ..schemas import working_hours_get_schema, working_hours_patch_schema
from ..serializers import WorkingHoursBulkUpdateRequest, WorkingHoursResponse


def ensure_working_hours(restaurant):
    existing_weekdays = set(
        RestaurantWorkingHours.objects.filter(restaurant=restaurant).values_list('weekday', flat=True)
    )
    missing = [
        RestaurantWorkingHours(restaurant=restaurant, weekday=weekday)
        for weekday, _ in RestaurantWorkingHours.Weekday.choices
        if weekday not in existing_weekdays
    ]
    if missing:
        RestaurantWorkingHours.objects.bulk_create(missing)


class RestaurantWorkingHoursView(APIView):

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

    @working_hours_get_schema
    def get(self, request, restaurant_id=None):
        restaurant, err = self._get_restaurant(request)
        if err:
            return err
        ensure_working_hours(restaurant)
        items = RestaurantWorkingHours.objects.filter(restaurant=restaurant).order_by('weekday')
        return Response(WorkingHoursResponse(items, many=True).data)

    @working_hours_patch_schema
    def patch(self, request, restaurant_id=None):
        restaurant, err = self._get_restaurant(request)
        if err:
            return err
        serializer = WorkingHoursBulkUpdateRequest(data=request.data)
        serializer.is_valid(raise_exception=True)
        for item in serializer.validated_data['items']:
            item = dict(item)
            weekday = item.pop('weekday')
            RestaurantWorkingHours.objects.update_or_create(
                restaurant=restaurant, weekday=weekday, defaults=item,
            )
        refresh_restaurant_public_cache(restaurant)
        items = RestaurantWorkingHours.objects.filter(restaurant=restaurant).order_by('weekday')
        return Response(WorkingHoursResponse(items, many=True).data)
