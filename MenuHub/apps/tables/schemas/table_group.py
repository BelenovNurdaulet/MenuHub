from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema, extend_schema_view

from MenuHub.core.http.serializers import DetailResponse
from ..serializers import (
    TableGroupCreateRequest,
    TableGroupListResponse,
    TableGroupResponse,
    TableGroupUpdateRequest,
)

table_group_schema = extend_schema_view(
    list=extend_schema(
        tags=['Table Groups'],
        summary='Список групп столов',
        parameters=[
            OpenApiParameter('page', int, description='Номер страницы', required=False),
            OpenApiParameter('pageSize', int, description='Элементов на странице (макс. 100)', required=False),
        ],
        responses={200: TableGroupListResponse(many=True)},
    ),
    create=extend_schema(
        tags=['Table Groups'],
        summary='Создать группу столов',
        request=TableGroupCreateRequest,
        responses={
            201: TableGroupResponse,
            400: OpenApiResponse(response=DetailResponse, description='Ошибка валидации'),
        },
    ),
    retrieve=extend_schema(
        tags=['Table Groups'],
        summary='Получить группу столов',
        responses={
            200: TableGroupResponse,
            404: OpenApiResponse(response=DetailResponse, description='Не найдена'),
        },
    ),
    partial_update=extend_schema(
        tags=['Table Groups'],
        summary='Обновить группу столов',
        request=TableGroupUpdateRequest,
        responses={
            200: TableGroupResponse,
            400: OpenApiResponse(response=DetailResponse, description='Ошибка валидации'),
            404: OpenApiResponse(response=DetailResponse, description='Не найдена'),
        },
    ),
    destroy=extend_schema(
        tags=['Table Groups'],
        summary='Удалить группу столов',
        description='Удаляет группу вместе со всеми её столами.',
        responses={204: OpenApiResponse(description='Удалена')},
    ),
)
