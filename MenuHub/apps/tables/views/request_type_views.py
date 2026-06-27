from rest_framework import viewsets
from rest_framework.permissions import AllowAny

from MenuHub.permissions import IsAdmin
from ..models import TableRequestType
from ..serializers import (
    TableRequestTypeCreateRequest,
    TableRequestTypeResponse,
    TableRequestTypeUpdateRequest,
)
from .request_type_schemas import request_type_schema


@request_type_schema
class TableRequestTypeViewSet(viewsets.ModelViewSet):
    queryset = TableRequestType.objects.all().order_by('code')
    http_method_names = ['get', 'post', 'patch', 'delete']

    def get_permissions(self):
        if self.action in ('create', 'partial_update', 'destroy'):
            return [IsAdmin()]
        return [AllowAny()]

    def get_serializer_class(self):
        if self.action == 'create':
            return TableRequestTypeCreateRequest
        if self.action == 'partial_update':
            return TableRequestTypeUpdateRequest
        return TableRequestTypeResponse
