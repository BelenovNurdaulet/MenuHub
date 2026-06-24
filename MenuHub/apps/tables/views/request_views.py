from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema
from rest_framework import status, viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from ..models import TableRequest
from MenuHub.serializers import DetailResponse
from ..serializers import (
    TableRequestCreateRequest,
    TableRequestResponse,
    TableRequestUpdateRequest,
)
from ..services import TableRequestService


class TableRequestViewSet(viewsets.ViewSet):

    def get_permissions(self):
        if self.action == 'create':
            return [AllowAny()]
        return [IsAuthenticated()]

    @extend_schema(
        tags=['Tables - Requests'],
        summary='Список запросов от столов',
        description='Доступно только персоналу. Фильтрация: `?status=pending`.',
        parameters=[
            OpenApiParameter('status', str, description='pending / completed / cancelled'),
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
        tags=['Tables - Requests'],
        summary='Создать запрос от стола',
        description='Публичный эндпоинт - гость отправляет запрос по токену QR-кода.',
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
        tags=['Tables - Requests'],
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
