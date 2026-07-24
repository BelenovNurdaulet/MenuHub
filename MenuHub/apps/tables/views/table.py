from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from MenuHub.core.http.mixins import TenantViewSetMixin
from MenuHub.core.http.pagination import StandardPagination
from MenuHub.core.http.permissions import IsAdmin
from ..models import Table
from ..schemas import bulk_delete_tables_schema, bulk_status_tables_schema, table_schema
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


@table_schema
class TableViewSet(TenantViewSetMixin, viewsets.ModelViewSet):
    queryset = Table.objects.all().order_by('number')
    http_method_names = ['get', 'post', 'patch', 'delete']
    pagination_class = StandardPagination

    def get_permissions(self):
        if self.action in ('create', 'partial_update', 'destroy', 'bulk_delete', 'bulk_status'):
            return [IsAdmin()]
        return [IsAuthenticated()]

    def get_serializer_class(self):
        if self.action == 'list':
            return TableListResponse
        if self.action == 'create':
            return TableCreateRequest
        if self.action == 'partial_update':
            return TableUpdateRequest
        if self.action == 'bulk_delete':
            return BulkTableIdsRequest
        if self.action == 'bulk_status':
            return BulkTableStatusRequest
        return TableResponse

    @bulk_delete_tables_schema
    @action(detail=False, methods=['post'], url_path='bulk-delete')
    def bulk_delete(self, request, **kwargs):
        serializer = BulkTableIdsRequest(data=request.data)
        serializer.is_valid(raise_exception=True)
        ids = serializer.validated_data['ids']

        queryset = self.get_queryset().filter(id__in=ids)
        deleted_ids = list(queryset.values_list('id', flat=True))
        queryset.delete()
        skipped_ids = [i for i in ids if i not in deleted_ids]
        return Response(BulkDeleteResponse({'deleted_ids': deleted_ids, 'skipped_ids': skipped_ids}).data)

    @bulk_status_tables_schema
    @action(detail=False, methods=['post'], url_path='bulk-status')
    def bulk_status(self, request, **kwargs):
        serializer = BulkTableStatusRequest(data=request.data)
        serializer.is_valid(raise_exception=True)
        ids = serializer.validated_data['ids']
        is_active = serializer.validated_data['is_active']

        queryset = self.get_queryset().filter(id__in=ids)
        updated_ids = list(queryset.values_list('id', flat=True))
        queryset.update(is_active=is_active)
        skipped_ids = [i for i in ids if i not in updated_ids]
        return Response(BulkStatusResponse({'updated_ids': updated_ids, 'skipped_ids': skipped_ids}).data)
