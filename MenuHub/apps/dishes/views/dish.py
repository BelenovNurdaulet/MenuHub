from rest_framework import viewsets
from rest_framework.filters import SearchFilter
from rest_framework.permissions import AllowAny

from MenuHub.core.http.mixins import TenantViewSetMixin
from MenuHub.core.http.pagination import StandardPagination
from MenuHub.core.http.permissions import IsAdmin
from MenuHub.core.i18n.lang import get_lang
from ..models import Dish
from ..schemas import dish_schema
from ..serializers import DishCreateRequest, DishListResponse, DishResponse, DishUpdateRequest


@dish_schema
class DishViewSet(TenantViewSetMixin, viewsets.ModelViewSet):
    queryset = Dish.objects.all()
    http_method_names = ['get', 'post', 'patch', 'delete']
    pagination_class = StandardPagination
    filter_backends = [SearchFilter]
    search_fields = [
        'name_ru', 'name_kz', 'name_en',
        'description_ru', 'description_kz', 'description_en',
    ]

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx['lang'] = get_lang(self.request)
        return ctx

    def get_queryset(self):
        # super() проходит через TenantViewSetMixin → фильтрует по restaurant
        qs = super().get_queryset().prefetch_related('variants', 'categories', 'tags')
        tag = self.request.query_params.get('tag')
        if tag:
            qs = qs.filter(tags__slug=tag).distinct()
        return qs

    def get_permissions(self):
        if self.action in ('create', 'partial_update', 'destroy'):
            return [IsAdmin()]
        return [AllowAny()]

    def get_serializer_class(self):
        if self.action == 'list':
            return DishListResponse
        if self.action == 'create':
            return DishCreateRequest
        if self.action == 'partial_update':
            return DishUpdateRequest
        return DishResponse
