from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from MenuHub.permissions import IsAdmin
from ..models import Table
from ..serializers import TableCreateRequest, TableResponse, TableUpdateRequest
from .table_schemas import table_schema


@table_schema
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
