from rest_framework import viewsets
from rest_framework.permissions import AllowAny

from MenuHub.core.http.mixins import TenantViewSetMixin
from MenuHub.core.http.pagination import StandardPagination
from MenuHub.core.http.permissions import IsAdmin
from MenuHub.core.i18n.lang import get_lang
from ..models import TableRequestType
from ..schemas import request_type_schema
from ..serializers import (
    TableRequestTypeCreateRequest,
    TableRequestTypeListResponse,
    TableRequestTypeResponse,
    TableRequestTypeUpdateRequest,
)


@request_type_schema
class TableRequestTypeViewSet(TenantViewSetMixin, viewsets.ModelViewSet):
    queryset = TableRequestType.objects.all().order_by('code')
    http_method_names = ['get', 'post', 'patch', 'delete']
    pagination_class = StandardPagination

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx['lang'] = get_lang(self.request)
        return ctx

    def get_permissions(self):
        if self.action in ('create', 'partial_update', 'destroy'):
            return [IsAdmin()]
        return [AllowAny()]

    def get_serializer_class(self):
        if self.action == 'list':
            return TableRequestTypeListResponse
        if self.action == 'create':
            return TableRequestTypeCreateRequest
        if self.action == 'partial_update':
            return TableRequestTypeUpdateRequest
        return TableRequestTypeResponse
