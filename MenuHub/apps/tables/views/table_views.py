from drf_spectacular.utils import OpenApiResponse, extend_schema, extend_schema_view
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from MenuHub.permissions import IsAdmin
from MenuHub.serializers import DetailResponse
from ..models import Table
from ..serializers import TableCreateRequest, TableResponse, TableUpdateRequest


@extend_schema_view(
    list=extend_schema(
        tags=['Tables - Management'],
        summary='Список столов',
        responses={200: TableResponse(many=True)},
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
class TableViewSet(viewsets.ModelViewSet):
    queryset = Table.objects.all().order_by('number')
    http_method_names = ['get', 'post', 'patch', 'delete']

    def get_permissions(self):
        if self.action in ('create', 'partial_update', 'destroy'):
            return [IsAdmin()]
        return [IsAuthenticated()]

    def get_serializer_class(self):
        if self.action == 'create':
            return TableCreateRequest
        if self.action == 'partial_update':
            return TableUpdateRequest
        return TableResponse
