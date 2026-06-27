from drf_spectacular.utils import OpenApiResponse, extend_schema, extend_schema_view

from MenuHub.serializers import DetailResponse
from .serializers import MenuCreateRequest, MenuResponse, MenuUpdateRequest

menu_schema = extend_schema_view(
    list=extend_schema(
        tags=['Menus'],
        summary='Список меню',
        responses={200: MenuResponse(many=True)},
    ),
    create=extend_schema(
        tags=['Menus'],
        summary='Создать меню',
        request=MenuCreateRequest,
        responses={
            201: MenuResponse,
            400: OpenApiResponse(response=DetailResponse, description='Ошибка валидации'),
        },
    ),
    retrieve=extend_schema(
        tags=['Menus'],
        summary='Получить меню',
        responses={
            200: MenuResponse,
            404: OpenApiResponse(response=DetailResponse, description='Не найдено'),
        },
    ),
    partial_update=extend_schema(
        tags=['Menus'],
        summary='Обновить меню',
        request=MenuUpdateRequest,
        responses={
            200: MenuResponse,
            400: OpenApiResponse(response=DetailResponse, description='Ошибка валидации'),
            404: OpenApiResponse(response=DetailResponse, description='Не найдено'),
        },
    ),
    destroy=extend_schema(
        tags=['Menus'],
        summary='Удалить меню',
        responses={204: OpenApiResponse(description='Удалено')},
    ),
)
