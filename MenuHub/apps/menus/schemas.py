from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema, extend_schema_view

from MenuHub.core.http.serializers import DetailResponse
from .serializers import MenuCreateRequest, MenuListResponse, MenuResponse, MenuUpdateRequest

menu_schema = extend_schema_view(
    list=extend_schema(
        tags=['Menus'],
        summary='Список меню',
        parameters=[
            OpenApiParameter('lang', str, description='Язык ответа', required=False, enum=['ru', 'kz', 'en']),
            OpenApiParameter(
                'search', str,
                description='Поиск по названию и описанию (ru / kz / en)',
                required=False,
            ),
            OpenApiParameter('page', int, description='Номер страницы', required=False),
            OpenApiParameter('pageSize', int, description='Элементов на странице (макс. 100)', required=False),
        ],
        responses={200: MenuListResponse(many=True)},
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
