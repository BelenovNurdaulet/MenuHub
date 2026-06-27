from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema, extend_schema_view

from MenuHub.core.http.serializers import DetailResponse
from ..serializers import (
    TableRequestTypeCreateRequest,
    TableRequestTypeListResponse,
    TableRequestTypeResponse,
    TableRequestTypeUpdateRequest,
)

request_type_schema = extend_schema_view(
    list=extend_schema(
        tags=['Table Request Types'],
        summary='Список типов запросов',
        parameters=[
            OpenApiParameter('lang', str, description='Язык ответа', required=False, enum=['ru', 'kz', 'en']),
            OpenApiParameter('page', int, description='Номер страницы', required=False),
            OpenApiParameter('pageSize', int, description='Элементов на странице (макс. 100)', required=False),
        ],
        responses={200: TableRequestTypeListResponse(many=True)},
    ),
    create=extend_schema(
        tags=['Table Request Types'],
        summary='Создать тип запроса',
        request=TableRequestTypeCreateRequest,
        responses={
            201: TableRequestTypeResponse,
            400: OpenApiResponse(response=DetailResponse, description='Ошибка валидации'),
        },
    ),
    retrieve=extend_schema(
        tags=['Table Request Types'],
        summary='Получить тип запроса',
        responses={200: TableRequestTypeResponse},
    ),
    partial_update=extend_schema(
        tags=['Table Request Types'],
        summary='Обновить тип запроса',
        request=TableRequestTypeUpdateRequest,
        responses={200: TableRequestTypeResponse},
    ),
    destroy=extend_schema(
        tags=['Table Request Types'],
        summary='Удалить тип запроса',
        responses={204: OpenApiResponse(description='Удалён')},
    ),
)
