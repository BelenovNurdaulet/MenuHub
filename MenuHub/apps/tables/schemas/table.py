from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema, extend_schema_view

from MenuHub.core.http.serializers import DetailResponse
from ..serializers import TableCreateRequest, TableListResponse, TableResponse, TableUpdateRequest

table_schema = extend_schema_view(
    list=extend_schema(
        tags=['Tables - Management'],
        summary='Список столов',
        parameters=[
            OpenApiParameter('page', int, description='Номер страницы', required=False),
            OpenApiParameter('pageSize', int, description='Элементов на странице (макс. 100)', required=False),
        ],
        responses={200: TableListResponse(many=True)},
    ),
    create=extend_schema(
        tags=['Tables - Management'],
        summary='Создать стол',
        request=TableCreateRequest,
        responses={
            201: TableResponse,
            400: OpenApiResponse(response=DetailResponse, description='Ошибка валидации'),
        },
    ),
    retrieve=extend_schema(
        tags=['Tables - Management'],
        summary='Получить стол',
        responses={
            200: TableResponse,
            404: OpenApiResponse(response=DetailResponse, description='Не найден'),
        },
    ),
    partial_update=extend_schema(
        tags=['Tables - Management'],
        summary='Обновить стол',
        request=TableUpdateRequest,
        responses={
            200: TableResponse,
            404: OpenApiResponse(response=DetailResponse, description='Не найден'),
        },
    ),
    destroy=extend_schema(
        tags=['Tables - Management'],
        summary='Удалить стол',
        responses={204: OpenApiResponse(description='Удалён')},
    ),
)
