from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from MenuHub.core.http.mixins import TenantViewSetMixin
from MenuHub.core.http.pagination import StandardPagination
from MenuHub.core.http.permissions import IsAdmin
from ..models import TableGroup
from ..schemas import table_group_schema
from ..serializers import (
    TableGroupCreateRequest,
    TableGroupListResponse,
    TableGroupResponse,
    TableGroupUpdateRequest,
)


@table_group_schema
class TableGroupViewSet(TenantViewSetMixin, viewsets.ModelViewSet):
    queryset = TableGroup.objects.all()
    http_method_names = ['get', 'post', 'patch', 'delete']
    pagination_class = StandardPagination

    def get_permissions(self):
        if self.action in ('create', 'partial_update', 'destroy'):
            return [IsAdmin()]
        return [IsAuthenticated()]

    def get_serializer_class(self):
        if self.action == 'list':
            return TableGroupListResponse
        if self.action == 'create':
            return TableGroupCreateRequest
        if self.action == 'partial_update':
            return TableGroupUpdateRequest
        return TableGroupResponse
