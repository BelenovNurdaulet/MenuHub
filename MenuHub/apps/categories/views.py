from drf_spectacular.utils import OpenApiResponse, extend_schema, extend_schema_view
from rest_framework import viewsets
from rest_framework.permissions import AllowAny

from MenuHub.permissions import IsAdmin
from MenuHub.serializers import DetailResponse
from .models import Category
from .serializers import CategoryCreateRequest, CategoryResponse, CategoryUpdateRequest


@extend_schema_view(
    list=extend_schema(
        tags=['Categories'],
        summary='Список категорий',
        responses={200: CategoryResponse(many=True)},
    ),
    create=extend_schema(
        tags=['Categories'],
        summary='Создать категорию',
        request=CategoryCreateRequest,
        responses={
            201: CategoryResponse,
            400: OpenApiResponse(response=DetailResponse, description='Ошибка валидации'),
        },
    ),
    retrieve=extend_schema(
        tags=['Categories'],
        summary='Получить категорию',
        responses={
            200: CategoryResponse,
            404: OpenApiResponse(response=DetailResponse, description='Не найдено'),
        },
    ),
    partial_update=extend_schema(
        tags=['Categories'],
        summary='Обновить категорию',
        request=CategoryUpdateRequest,
        responses={
            200: CategoryResponse,
            400: OpenApiResponse(response=DetailResponse, description='Ошибка валидации'),
            404: OpenApiResponse(response=DetailResponse, description='Не найдено'),
        },
    ),
    destroy=extend_schema(
        tags=['Categories'],
        summary='Удалить категорию',
        responses={204: OpenApiResponse(description='Удалено')},
    ),
)
class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.select_related('menu').all()
    http_method_names = ['get', 'post', 'patch', 'delete']

    def get_permissions(self):
        if self.action in ('create', 'partial_update', 'destroy'):
            return [IsAdmin()]
        return [AllowAny()]

    def get_serializer_class(self):
        if self.action == 'create':
            return CategoryCreateRequest
        if self.action == 'partial_update':
            return CategoryUpdateRequest
        return CategoryResponse
