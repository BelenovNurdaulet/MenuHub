from rest_framework import viewsets

from MenuHub.core.cache.public import clear_restaurant_public_cache, refresh_restaurant_public_cache
from MenuHub.core.http.pagination import StandardPagination
from MenuHub.core.http.permissions import IsSuperAdmin
from ..models import Restaurant
from ..schemas import restaurant_schema
from ..serializers import (
    RestaurantCreateRequest,
    RestaurantListResponse,
    RestaurantResponse,
    RestaurantUpdateRequest,
)


@restaurant_schema
class RestaurantViewSet(viewsets.ModelViewSet):
    queryset = Restaurant.objects.all()
    http_method_names = ['get', 'post', 'patch', 'delete']
    permission_classes = [IsSuperAdmin]
    pagination_class = StandardPagination

    def get_serializer_class(self):
        if self.action == 'list':
            return RestaurantListResponse
        if self.action == 'create':
            return RestaurantCreateRequest
        if self.action == 'partial_update':
            return RestaurantUpdateRequest
        return RestaurantResponse

    def perform_create(self, serializer):
        instance = serializer.save()
        refresh_restaurant_public_cache(instance)

    def perform_update(self, serializer):
        # Покрывает и переименование/смену slug (профиль/меню кешируются под старым
        # restaurant.id, но встраивают name/slug в тело payload'а), и is_active=False
        # (refresh_restaurant_public_cache сам переключается на очистку кеша в этом
        # случае — см. core/cache/public.py).
        instance = serializer.save()
        refresh_restaurant_public_cache(instance)

    def perform_destroy(self, instance):
        restaurant_id = instance.id
        instance.delete()
        clear_restaurant_public_cache(restaurant_id)
