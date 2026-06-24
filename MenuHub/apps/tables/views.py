from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema, extend_schema_view
from rest_framework import status, viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated

from .models import Table, TableRequest, TableRequestType
from .serializers import (
    DetailResponse,
    TableCreateRequest,
    TableRequestCreateRequest,
    TableRequestResponse,
    TableRequestTypeCreateRequest,
    TableRequestTypeResponse,
    TableRequestTypeUpdateRequest,
    TableRequestUpdateRequest,
    TableResponse,
    TableUpdateRequest,
)
from .services import TableRequestService

from rest_framework.response import Response


# ── Table ─────────────────────────────────────────────────────────────────────

@extend_schema_view(
    list=extend_schema(
        tags=['Tables'],
        summary='Список столов',
        responses={200: TableResponse(many=True)},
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
        responses={
            204: OpenApiResponse(description='Удалён'),
            404: OpenApiResponse(response=DetailResponse, description='Не найден'),
        },
    ),
)
class TableViewSet(viewsets.ModelViewSet):
    queryset = Table.objects.all().order_by('number')
    http_method_names = ['get', 'post', 'patch', 'delete']

    def get_serializer_class(self):
        if self.action == 'create':
            return TableCreateRequest
        if self.action == 'partial_update':
            return TableUpdateRequest
        return TableResponse


# ── TableRequestType ──────────────────────────────────────────────────────────

@extend_schema_view(
    list=extend_schema(
        tags=['Tables'],
        summary='Список типов запросов',
        responses={200: TableRequestTypeResponse(many=True)},
    ),
    create=extend_schema(
        tags=['Tables'],
        summary='Создать тип запроса',
        request=TableRequestTypeCreateRequest,
        responses={
            201: TableRequestTypeResponse,
            400: OpenApiResponse(response=DetailResponse, description='Ошибка валидации'),
        },
    ),
    retrieve=extend_schema(
        tags=['Tables'],
        summary='Получить тип запроса',
        responses={200: TableRequestTypeResponse},
    ),
    partial_update=extend_schema(
        tags=['Tables'],
        summary='Обновить тип запроса',
        request=TableRequestTypeUpdateRequest,
        responses={200: TableRequestTypeResponse},
    ),
    destroy=extend_schema(
        tags=['Tables'],
        summary='Удалить тип запроса',
        responses={204: OpenApiResponse(description='Удалён')},
    ),
)
class TableRequestTypeViewSet(viewsets.ModelViewSet):
    queryset = TableRequestType.objects.all().order_by('code')
    http_method_names = ['get', 'post', 'patch', 'delete']

    def get_serializer_class(self):
        if self.action == 'create':
            return TableRequestTypeCreateRequest
        if self.action == 'partial_update':
            return TableRequestTypeUpdateRequest
        return TableRequestTypeResponse


# ── TableRequest ──────────────────────────────────────────────────────────────

class TableRequestViewSet(viewsets.ViewSet):

    def get_permissions(self):
        if self.action == 'create':
            return [AllowAny()]
        return [IsAuthenticated()]

    @extend_schema(
        tags=['Tables'],
        summary='Список запросов от столов',
        description='Доступно только персоналу. Фильтрация: `?status=pending`.',
        parameters=[
            OpenApiParameter('status', str, description='Фильтр по статусу: pending / completed / cancelled'),
        ],
        responses={200: TableRequestResponse(many=True)},
    )
    def list(self, request):
        qs = TableRequest.objects.select_related('table', 'request_type').order_by('-created_at')
        status_filter = request.query_params.get('status')
        if status_filter:
            qs = qs.filter(status=status_filter)
        return Response(TableRequestResponse(qs, many=True).data)

    @extend_schema(
        tags=['Tables'],
        summary='Создать запрос от стола',
        description='Публичный эндпоинт — гость отправляет запрос по токену QR-кода.',
        request=TableRequestCreateRequest,
        responses={
            201: TableRequestResponse,
            400: OpenApiResponse(response=DetailResponse, description='Неверный токен или тип запроса'),
        },
    )
    def create(self, request):
        serializer = TableRequestCreateRequest(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            table_request = TableRequestService.create(**serializer.validated_data)
        except ValueError as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(TableRequestResponse(table_request).data, status=status.HTTP_201_CREATED)

    @extend_schema(
        tags=['Tables'],
        summary='Обновить статус запроса',
        description='Официант отмечает запрос как выполненный или отменённый.',
        request=TableRequestUpdateRequest,
        responses={
            200: TableRequestResponse,
            404: OpenApiResponse(response=DetailResponse, description='Запрос не найден'),
        },
    )
    def partial_update(self, request, pk=None):
        serializer = TableRequestUpdateRequest(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            table_request = TableRequestService.update_status(pk, serializer.validated_data['status'])
        except TableRequest.DoesNotExist:
            return Response({'detail': 'Запрос не найден.'}, status=status.HTTP_404_NOT_FOUND)
        return Response(TableRequestResponse(table_request).data)
