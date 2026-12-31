from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from MenuHub.core.cache.public import refresh_restaurant_public_cache
from MenuHub.core.http.permissions import IsAdmin
from ..models import Dish, DishSchedule
from ..schemas import dish_schedule_get_schema, dish_schedule_patch_schema
from ..serializers import DishScheduleBulkUpdateRequest, DishScheduleResponse


def ensure_dish_schedule(dish):
    existing_weekdays = set(
        DishSchedule.objects.filter(dish=dish).values_list('weekday', flat=True)
    )
    missing = [
        DishSchedule(dish=dish, weekday=weekday)
        for weekday, _ in DishSchedule.Weekday.choices
        if weekday not in existing_weekdays
    ]
    if missing:
        DishSchedule.objects.bulk_create(missing)


class DishScheduleView(APIView):

    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsAdmin()]

    def _get_dish(self, request, dish_id):
        restaurant = getattr(request, 'restaurant', None)
        if restaurant is None:
            return None, Response(
                {'detail': 'Ресторан не определён.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        dish = Dish.objects.filter(id=dish_id, restaurant=restaurant).first()
        if dish is None:
            return None, Response(
                {'detail': 'Блюдо не найдено.'},
                status=status.HTTP_404_NOT_FOUND,
            )
        return dish, None

    def _schedule_queryset(self, dish):
        return DishSchedule.objects.filter(dish=dish).order_by('weekday')

    @dish_schedule_get_schema
    def get(self, request, restaurant_id=None, dish_id=None):
        dish, err = self._get_dish(request, dish_id)
        if err:
            return err
        ensure_dish_schedule(dish)
        return Response(DishScheduleResponse(self._schedule_queryset(dish), many=True).data)

    @dish_schedule_patch_schema
    def patch(self, request, restaurant_id=None, dish_id=None):
        dish, err = self._get_dish(request, dish_id)
        if err:
            return err
        serializer = DishScheduleBulkUpdateRequest(data=request.data)
        serializer.is_valid(raise_exception=True)

        for item in serializer.validated_data['items']:
            weekday = item['weekday']
            DishSchedule.objects.update_or_create(
                dish=dish,
                weekday=weekday,
                defaults={
                    'mode': item['mode'],
                    'starts_at': item.get('starts_at'),
                    'ends_at': item.get('ends_at'),
                },
            )
        refresh_restaurant_public_cache(request.restaurant)

        return Response(DishScheduleResponse(self._schedule_queryset(dish), many=True).data)
