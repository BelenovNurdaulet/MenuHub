from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema, extend_schema_view
from rest_framework import viewsets
from rest_framework.permissions import AllowAny

from MenuHub.permissions import IsAdmin
from MenuHub.serializers import DetailResponse
from .models import Dish, DishVariant
from .serializers import (
    DishCreateRequest, DishResponse, DishUpdateRequest,
    DishVariantCreateRequest, DishVariantResponse, DishVariantUpdateRequest,
)


@extend_schema_view(
    list=extend_schema(
        tags=['Dishes'],
        summary='Список блюд',
        responses={200: DishResponse(many=True)},
    ),
    create=extend_schema(
        tags=['Dishes'],
        summary='Создать блюдо',
        request=DishCreateRequest,
        responses={
            201: DishResponse,
            400: OpenApiResponse(response=DetailResponse, description='Ошибка валидации'),
        },
    ),
    retrieve=extend_schema(
        tags=['Dishes'],
        summary='Получить блюдо',
        responses={
            200: DishResponse,
            404: OpenApiResponse(response=DetailResponse, description='Не найдено'),
        },
    ),
    partial_update=extend_schema(
        tags=['Dishes'],
        summary='Обновить блюдо',
        request=DishUpdateRequest,
        responses={
            200: DishResponse,
            400: OpenApiResponse(response=DetailResponse, description='Ошибка валидации'),
            404: OpenApiResponse(response=DetailResponse, description='Не найдено'),
        },
    ),
    destroy=extend_schema(
        tags=['Dishes'],
        summary='Удалить блюдо',
        responses={204: OpenApiResponse(description='Удалено')},
    ),
)
class DishViewSet(viewsets.ModelViewSet):
    queryset = Dish.objects.prefetch_related('variants', 'categories').all()
    http_method_names = ['get', 'post', 'patch', 'delete']

    def get_permissions(self):
        if self.action in ('create', 'partial_update', 'destroy'):
            return [IsAdmin()]
        return [AllowAny()]

    def get_serializer_class(self):
        if self.action == 'create':
            return DishCreateRequest
        if self.action == 'partial_update':
            return DishUpdateRequest
        return DishResponse


@extend_schema_view(
    list=extend_schema(
        tags=['Dishes - Variants'],
        summary='Список вариантов блюд',
        parameters=[
            OpenApiParameter(name='dish', description='Фильтр по ID блюда', required=False, type=int),
        ],
        responses={200: DishVariantResponse(many=True)},
    ),
    create=extend_schema(
        tags=['Dishes - Variants'],
        summary='Добавить вариант блюда',
        request=DishVariantCreateRequest,
        responses={
            201: DishVariantResponse,
            400: OpenApiResponse(response=DetailResponse, description='Ошибка валидации'),
        },
    ),
    retrieve=extend_schema(
        tags=['Dishes - Variants'],
        summary='Получить вариант блюда',
        responses={
            200: DishVariantResponse,
            404: OpenApiResponse(response=DetailResponse, description='Не найдено'),
        },
    ),
    partial_update=extend_schema(
        tags=['Dishes - Variants'],
        summary='Обновить вариант блюда',
        request=DishVariantUpdateRequest,
        responses={
            200: DishVariantResponse,
            400: OpenApiResponse(response=DetailResponse, description='Ошибка валидации'),
            404: OpenApiResponse(response=DetailResponse, description='Не найдено'),
        },
    ),
    destroy=extend_schema(
        tags=['Dishes - Variants'],
        summary='Удалить вариант блюда',
        responses={204: OpenApiResponse(description='Удалено')},
    ),
)
class DishVariantViewSet(viewsets.ModelViewSet):
    http_method_names = ['get', 'post', 'patch', 'delete']

    def get_queryset(self):
        qs = DishVariant.objects.select_related('dish').order_by('dish_id', 'sort_order')
        dish_id = self.request.query_params.get('dish')
        if dish_id:
            qs = qs.filter(dish_id=dish_id)
        return qs

    def get_permissions(self):
        if self.action in ('create', 'partial_update', 'destroy'):
            return [IsAdmin()]
        return [AllowAny()]

    def get_serializer_class(self):
        if self.action == 'create':
            return DishVariantCreateRequest
        if self.action == 'partial_update':
            return DishVariantUpdateRequest
        return DishVariantResponse
