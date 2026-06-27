from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema, extend_schema_view

from MenuHub.core.http.serializers import DetailResponse
from .serializers import CategoryCreateRequest, CategoryListResponse, CategoryResponse, CategoryUpdateRequest

category_schema = extend_schema_view(
    list=extend_schema(
        tags=['Categories'],
        summary='Список категорий',
        parameters=[
            OpenApiParameter('lang', str, description='Язык ответа', required=False, enum=['ru', 'kz', 'en']),
            OpenApiParameter(
                'search', str,
                description='Поиск по названию (ru / kz / en)',
                required=False,
            ),
            OpenApiParameter('page', int, description='Номер страницы', required=False),
            OpenApiParameter('pageSize', int, description='Элементов на странице (макс. 100)', required=False),
        ],
        responses={200: CategoryListResponse(many=True)},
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
