from drf_spectacular.utils import OpenApiResponse, extend_schema, extend_schema_view
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from MenuHub.permissions import IsAdmin
from MenuHub.serializers import DetailResponse
from ..models import TableRequestType
from ..serializers import (
    TableRequestTypeCreateRequest,
    TableRequestTypeResponse,
    TableRequestTypeUpdateRequest,
)


@extend_schema_view(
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
class TableRequestTypeViewSet(viewsets.ModelViewSet):
    queryset = TableRequestType.objects.all().order_by('code')
    http_method_names = ['get', 'post', 'patch', 'delete']

    def get_permissions(self):
        if self.action in ('create', 'partial_update', 'destroy'):
            return [IsAdmin()]
        return [IsAuthenticated()]

    def get_serializer_class(self):
        if self.action == 'create':
            return TableRequestTypeCreateRequest
        if self.action == 'partial_update':
            return TableRequestTypeUpdateRequest
        return TableRequestTypeResponse
