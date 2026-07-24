from rest_framework import viewsets
from rest_framework.filters import SearchFilter
from rest_framework.permissions import AllowAny

from MenuHub.core.cache.public import refresh_restaurant_public_cache
from MenuHub.core.http.pagination import StandardPagination
from MenuHub.core.http.permissions import IsAdmin
from MenuHub.core.i18n.lang import get_lang
from .models import Category
from .schemas import category_schema
from .serializers import CategoryCreateRequest, CategoryListResponse, CategoryResponse, CategoryUpdateRequest


@category_schema
class CategoryViewSet(viewsets.ModelViewSet):
    http_method_names = ['get', 'post', 'patch', 'delete']
    pagination_class = StandardPagination
    filter_backends = [SearchFilter]
    search_fields = ['name_ru', 'name_kz', 'name_en']

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx['lang'] = get_lang(self.request)
        return ctx

    def get_queryset(self):
        restaurant = getattr(self.request, 'restaurant', None)
        if restaurant is None:
            return Category.objects.none()
        return Category.objects.filter(menu__restaurant=restaurant).select_related('menu')

    def get_permissions(self):
        if self.action in ('create', 'partial_update', 'destroy'):
            return [IsAdmin()]
        return [AllowAny()]

    def get_serializer_class(self):
        if self.action == 'list':
            return CategoryListResponse
        if self.action == 'create':
            return CategoryCreateRequest
        if self.action == 'partial_update':
            return CategoryUpdateRequest
        return CategoryResponse

    def perform_create(self, serializer):
        instance = serializer.save()
        refresh_restaurant_public_cache(instance.menu.restaurant)

    def perform_update(self, serializer):
        instance = serializer.save()
        refresh_restaurant_public_cache(instance.menu.restaurant)

    def perform_destroy(self, instance):
        restaurant = instance.menu.restaurant
        instance.delete()
        refresh_restaurant_public_cache(restaurant)
