from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from MenuHub.core.http.mixins import TenantViewSetMixin
from MenuHub.core.http.pagination import StandardPagination
from MenuHub.core.http.permissions import IsAdmin
from ..models import Table
from ..schemas import table_schema
from ..serializers import TableCreateRequest, TableListResponse, TableResponse, TableUpdateRequest


@table_schema
class TableViewSet(TenantViewSetMixin, viewsets.ModelViewSet):
    queryset = Table.objects.all().order_by('number')
    http_method_names = ['get', 'post', 'patch', 'delete']
    pagination_class = StandardPagination

    def get_permissions(self):
        if self.action in ('create', 'partial_update', 'destroy'):
            return [IsAdmin()]
        return [IsAuthenticated()]

    def get_serializer_class(self):
        if self.action == 'list':
            return TableListResponse
        if self.action == 'create':
            return TableCreateRequest
        if self.action == 'partial_update':
            return TableUpdateRequest
        return TableResponse
