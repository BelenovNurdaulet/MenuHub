from rest_framework import viewsets
from rest_framework.permissions import AllowAny

from MenuHub.pagination import StandardPagination
from MenuHub.permissions import IsAdmin
from ..models import Dish
from ..schemas import dish_schema
from ..serializers import DishCreateRequest, DishResponse, DishUpdateRequest


@dish_schema
class DishViewSet(viewsets.ModelViewSet):
    http_method_names = ['get', 'post', 'patch', 'delete']
    pagination_class = StandardPagination

    def get_queryset(self):
        qs = Dish.objects.prefetch_related('variants', 'categories', 'tags').all()
        tag = self.request.query_params.get('tag')
        if tag:
            qs = qs.filter(tags__slug=tag).distinct()
        return qs

    def get_permissions(self):
        if self.action in ('create', 'partial_update', 'destroy'):
            return [IsAdmin()]
        return [AllowAny()]

    def get_serializer_class(self):
        if self.action == 'create':
            return DishCreateRequest
        if self.action == 'partial_update':
            return DishUpdateRequest
        return DishResponse
