from rest_framework import status, viewsets
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle

from MenuHub.core.http.pagination import StandardPagination
from MenuHub.core.http.permissions import IsRestaurantStaff
from MenuHub.core.i18n.lang import get_lang
from ..models import TableRequest
from ..schemas import create_schema, list_schema, partial_update_schema
from ..serializers import (
    TableRequestCreateRequest,
    TableRequestResponse,
    TableRequestUpdateRequest,
)
from ..services import TableRequestService


class TableRequestViewSet(viewsets.GenericViewSet):
    pagination_class = StandardPagination

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx['lang'] = get_lang(self.request)
        return ctx

    def get_permissions(self):
        if self.action == 'create':
            return [AllowAny()]
        return [IsRestaurantStaff()]

    def get_throttles(self):
        # Только create анонимный (AllowAny) — list/partial_update уже под
        # IsRestaurantStaff, их троттлить нет смысла.
        if self.action == 'create':
            self.throttle_scope = 'table_request_create'
            return [ScopedRateThrottle()]
        return []

    @list_schema
    def list(self, request, *args, **kwargs):
        restaurant = getattr(request, 'restaurant', None)
        if restaurant is None:
            return Response({'detail': 'Ресторан не определён.'}, status=status.HTTP_400_BAD_REQUEST)
        qs = (
            TableRequest.objects
            .filter(table__restaurant=restaurant)
            .select_related('table', 'request_type')
            .order_by('-created_at')
        )
        status_filter = request.query_params.get('status')
        if status_filter:
            qs = qs.filter(status=status_filter)
        page = self.paginate_queryset(qs)
        if page is not None:
            return self.get_paginated_response(TableRequestResponse(page, many=True).data)
        return Response(TableRequestResponse(qs, many=True).data)

    @create_schema
    def create(self, request, *args, **kwargs):
        restaurant = getattr(request, 'restaurant', None)
        if restaurant is None:
            return Response({'detail': 'Ресторан не определён.'}, status=status.HTTP_400_BAD_REQUEST)
        serializer = TableRequestCreateRequest(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            table_request = TableRequestService.create(
                restaurant=restaurant,
                **serializer.validated_data,
            )
        except ValueError as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(TableRequestResponse(table_request).data, status=status.HTTP_201_CREATED)

    @partial_update_schema
    def partial_update(self, request, *args, pk=None, **kwargs):
        restaurant = getattr(request, 'restaurant', None)
        serializer = TableRequestUpdateRequest(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            table_request = TableRequestService.update_status(
                pk=pk,
                status=serializer.validated_data['status'],
                restaurant=restaurant,
            )
        except TableRequest.DoesNotExist:
            return Response({'detail': 'Запрос не найден.'}, status=status.HTTP_404_NOT_FOUND)
        return Response(TableRequestResponse(table_request).data)
