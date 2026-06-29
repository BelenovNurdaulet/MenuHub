from drf_spectacular.utils import extend_schema, extend_schema_view

from ..serializers import (
    RestaurantCreateRequest,
    RestaurantListResponse,
    RestaurantResponse,
    RestaurantUpdateRequest,
)

restaurant_schema = extend_schema_view(
    list=extend_schema(tags=['Restaurants'], summary='Список ресторанов', responses={200: RestaurantListResponse(many=True)}),
    retrieve=extend_schema(tags=['Restaurants'], summary='Детали ресторана', responses={200: RestaurantResponse}),
    create=extend_schema(tags=['Restaurants'], summary='Создать ресторан', request=RestaurantCreateRequest, responses={201: RestaurantResponse}),
    partial_update=extend_schema(tags=['Restaurants'], summary='Обновить ресторан', request=RestaurantUpdateRequest, responses={200: RestaurantResponse}),
    destroy=extend_schema(tags=['Restaurants'], summary='Удалить ресторан', responses={204: None}),
)
