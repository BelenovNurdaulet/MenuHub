from rest_framework import viewsets
from rest_framework.filters import SearchFilter
from rest_framework.permissions import AllowAny

from MenuHub.core.http.mixins import TenantViewSetMixin
from MenuHub.core.http.pagination import StandardPagination
from MenuHub.core.http.permissions import IsAdmin
from MenuHub.core.i18n.lang import get_lang
from .models import Menu
from .schemas import menu_schema
from .serializers import MenuCreateRequest, MenuListResponse, MenuResponse, MenuUpdateRequest


@menu_schema
class MenuViewSet(TenantViewSetMixin, viewsets.ModelViewSet):
    queryset = Menu.objects.all()
    http_method_names = ['get', 'post', 'patch', 'delete']
    pagination_class = StandardPagination
    filter_backends = [SearchFilter]
    search_fields = [
        'name_ru', 'name_kz', 'name_en',
        'description_ru', 'description_kz', 'description_en',
    ]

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
            return MenuListResponse
        if self.action == 'create':
            return MenuCreateRequest
        if self.action == 'partial_update':
            return MenuUpdateRequest
        return MenuResponse
