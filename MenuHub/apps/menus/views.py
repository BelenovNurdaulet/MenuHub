from drf_spectacular.utils import OpenApiResponse, extend_schema, extend_schema_view
from rest_framework import viewsets
from rest_framework.permissions import AllowAny

from MenuHub.permissions import IsAdmin
from MenuHub.serializers import DetailResponse
from .models import Menu
from .serializers import MenuCreateRequest, MenuResponse, MenuUpdateRequest


@extend_schema_view(
    list=extend_schema(
        tags=['Menus'],
        summary='Список меню',
        responses={200: MenuResponse(many=True)},
    ),
    create=extend_schema(
        tags=['Menus'],
        summary='Создать меню',
        request=MenuCreateRequest,
        responses={
            201: MenuResponse,
            400: OpenApiResponse(response=DetailResponse, description='Ошибка валидации'),
        },
    ),
    retrieve=extend_schema(
        tags=['Menus'],
        summary='Получить меню',
        responses={
            200: MenuResponse,
            404: OpenApiResponse(response=DetailResponse, description='Не найдено'),
        },
    ),
    partial_update=extend_schema(
        tags=['Menus'],
        summary='Обновить меню',
        request=MenuUpdateRequest,
        responses={
            200: MenuResponse,
            400: OpenApiResponse(response=DetailResponse, description='Ошибка валидации'),
            404: OpenApiResponse(response=DetailResponse, description='Не найдено'),
        },
    ),
    destroy=extend_schema(
        tags=['Menus'],
        summary='Удалить меню',
        responses={204: OpenApiResponse(description='Удалено')},
    ),
)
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
