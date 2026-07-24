from rest_framework import viewsets
from rest_framework.filters import SearchFilter
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from MenuHub.core.http.mixins import TenantViewSetMixin
from MenuHub.core.http.pagination import StandardPagination
from MenuHub.core.http.permissions import IsAdmin
from MenuHub.core.i18n.lang import get_lang
from MenuHub.apps.promotions.services import resolve_promotions_for_dishes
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
        qs = super().get_queryset().prefetch_related(
            'variants', 'categories', 'tags', 'marketing_labels',
        )
        tag = self.request.query_params.get('tag')
        if tag:
            qs = qs.filter(tags__slug=tag).distinct()
        marketing_label = self.request.query_params.get('marketing_label')
        if marketing_label:
            qs = qs.filter(marketing_labels__slug=marketing_label).distinct()
        is_available = self.request.query_params.get('is_available')
        if is_available is not None:
            qs = qs.filter(is_available=is_available.lower() in ('true', '1'))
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

    def list(self, request, *args, **kwargs):
        # Резолвим акции одним запросом на всю страницу, а не по одной на блюдо
        # (resolve_dish_promotion per-item дал бы N+1) — см. promotions.services.
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        dishes = page if page is not None else queryset
        context = self.get_serializer_context()
        context['promotions_by_dish'] = resolve_promotions_for_dishes(dishes)
        serializer = self.get_serializer(dishes, many=True, context=context)
        if page is not None:
            return self.get_paginated_response(serializer.data)
        return Response(serializer.data)
