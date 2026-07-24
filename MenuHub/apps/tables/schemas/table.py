from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema, extend_schema_view

from MenuHub.core.http.serializers import DetailResponse
from ..serializers import (
    BulkDeleteResponse,
    BulkStatusResponse,
    BulkTableIdsRequest,
    BulkTableStatusRequest,
    TableCreateRequest,
    TableListResponse,
    TableResponse,
    TableUpdateRequest,
)

table_schema = extend_schema_view(
    list=extend_schema(
        tags=['Tables'],
        summary='Список столов',
        parameters=[
            OpenApiParameter('page', int, description='Номер страницы', required=False),
            OpenApiParameter('pageSize', int, description='Элементов на странице (макс. 100)', required=False),
        ],
        responses={200: TableListResponse(many=True)},
    ),
    create=extend_schema(
        tags=['Tables'],
        summary='Создать стол',
        request=TableCreateRequest,
        responses={
            201: TableResponse,
            400: OpenApiResponse(response=DetailResponse, description='Ошибка валидации'),
        },
    ),
    retrieve=extend_schema(
        tags=['Tables'],
        summary='Получить стол',
        responses={
            200: TableResponse,
            404: OpenApiResponse(response=DetailResponse, description='Не найден'),
        },
    ),
    partial_update=extend_schema(
        tags=['Tables'],
        summary='Обновить стол',
        request=TableUpdateRequest,
        responses={
            200: TableResponse,
            404: OpenApiResponse(response=DetailResponse, description='Не найден'),
        },
    ),
    destroy=extend_schema(
        tags=['Tables'],
        summary='Удалить стол',
        responses={204: OpenApiResponse(description='Удалён')},
    ),
)

bulk_delete_tables_schema = extend_schema(
    tags=['Tables'],
    summary='Массовое удаление столов',
    request=BulkTableIdsRequest,
    responses={
        200: BulkDeleteResponse,
        400: OpenApiResponse(response=DetailResponse, description='Ошибка валидации'),
    },
)

bulk_status_tables_schema = extend_schema(
    tags=['Tables'],
    summary='Массовая смена статуса столов',
    request=BulkTableStatusRequest,
    responses={
        200: BulkStatusResponse,
        400: OpenApiResponse(response=DetailResponse, description='Ошибка валидации'),
    },
)
