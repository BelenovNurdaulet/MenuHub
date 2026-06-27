from drf_spectacular.utils import OpenApiResponse, extend_schema, extend_schema_view

from MenuHub.serializers import DetailResponse
from .serializers import CategoryCreateRequest, CategoryResponse, CategoryUpdateRequest

category_schema = extend_schema_view(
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
