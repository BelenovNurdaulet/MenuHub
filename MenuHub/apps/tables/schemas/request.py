from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema

from MenuHub.core.http.serializers import DetailResponse
from ..serializers import (
    TableRequestCreateRequest,
    TableRequestResponse,
    TableRequestUpdateRequest,
)

list_schema = extend_schema(
    tags=['Table Requests'],
    summary='Список запросов от столов',
    description='Доступно только персоналу. Фильтрация: `?status=pending`.',
    parameters=[
        OpenApiParameter('lang', str, description='Язык ответа', required=False, enum=['ru', 'kz', 'en']),
        OpenApiParameter('status', str, description='pending / completed / cancelled', required=False),
        OpenApiParameter('page', int, description='Номер страницы', required=False),
        OpenApiParameter('pageSize', int, description='Элементов на странице (макс. 100)', required=False),
    ],
    responses={200: TableRequestResponse(many=True)},
)

create_schema = extend_schema(
    tags=['Table Requests'],
    summary='Создать запрос от стола',
    description='Публичный эндпоинт - гость отправляет запрос по токену QR-кода.',
    request=TableRequestCreateRequest,
    responses={
        201: TableRequestResponse,
        400: OpenApiResponse(response=DetailResponse, description='Неверный токен или тип запроса'),
    },
)

partial_update_schema = extend_schema(
    tags=['Table Requests'],
    summary='Обновить статус запроса',
    description='Официант отмечает запрос как выполненный или отменённый.',
    request=TableRequestUpdateRequest,
    responses={
        200: TableRequestResponse,
        404: OpenApiResponse(response=DetailResponse, description='Запрос не найден'),
    },
)
