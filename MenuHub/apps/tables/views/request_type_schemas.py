from drf_spectacular.utils import OpenApiResponse, extend_schema, extend_schema_view

from MenuHub.serializers import DetailResponse
from ..serializers import (
    TableRequestTypeCreateRequest,
    TableRequestTypeResponse,
    TableRequestTypeUpdateRequest,
)

request_type_schema = extend_schema_view(
    list=extend_schema(
        tags=['Tables - Request Types'],
        summary='Список типов запросов',
        responses={200: TableRequestTypeResponse(many=True)},
    ),
    create=extend_schema(
        tags=['Tables - Request Types'],
        summary='Создать тип запроса',
        request=TableRequestTypeCreateRequest,
        responses={
            201: TableRequestTypeResponse,
            400: OpenApiResponse(response=DetailResponse, description='Ошибка валидации'),
        },
    ),
    retrieve=extend_schema(
        tags=['Tables - Request Types'],
        summary='Получить тип запроса',
        responses={200: TableRequestTypeResponse},
    ),
    partial_update=extend_schema(
        tags=['Tables - Request Types'],
        summary='Обновить тип запроса',
        request=TableRequestTypeUpdateRequest,
        responses={200: TableRequestTypeResponse},
    ),
    destroy=extend_schema(
        tags=['Tables - Request Types'],
        summary='Удалить тип запроса',
        responses={204: OpenApiResponse(description='Удалён')},
    ),
)
