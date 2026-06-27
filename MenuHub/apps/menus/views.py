from rest_framework import viewsets
from rest_framework.permissions import AllowAny

from MenuHub.permissions import IsAdmin
from .models import Menu
from .schemas import menu_schema
from .serializers import MenuCreateRequest, MenuResponse, MenuUpdateRequest


@menu_schema
class MenuViewSet(viewsets.ModelViewSet):
    queryset = Menu.objects.all()
    http_method_names = ['get', 'post', 'patch', 'delete']

    def get_permissions(self):
        if self.action in ('create', 'partial_update', 'destroy'):
            return [IsAdmin()]
        return [AllowAny()]

    def get_serializer_class(self):
        if self.action == 'create':
            return MenuCreateRequest
        if self.action == 'partial_update':
            return MenuUpdateRequest
        return MenuResponse
