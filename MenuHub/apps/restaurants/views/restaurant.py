from rest_framework import viewsets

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
