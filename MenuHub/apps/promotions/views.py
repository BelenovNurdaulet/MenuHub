from drf_spectacular.utils import OpenApiResponse, extend_schema, extend_schema_view
from rest_framework import viewsets
from rest_framework.permissions import AllowAny

from MenuHub.permissions import IsAdmin
from MenuHub.serializers import DetailResponse
from .models import Promotion
from .serializers import PromotionCreateRequest, PromotionResponse, PromotionUpdateRequest


@extend_schema_view(
    list=extend_schema(
        tags=['Promotions'],
        summary='Список акций',
        responses={200: PromotionResponse(many=True)},
    ),
    create=extend_schema(
        tags=['Promotions'],
        summary='Создать акцию',
        request=PromotionCreateRequest,
        responses={
            201: PromotionResponse,
            400: OpenApiResponse(response=DetailResponse, description='Ошибка валидации'),
        },
    ),
    retrieve=extend_schema(
        tags=['Promotions'],
        summary='Получить акцию',
        responses={
            200: PromotionResponse,
            404: OpenApiResponse(response=DetailResponse, description='Не найдено'),
        },
    ),
    partial_update=extend_schema(
        tags=['Promotions'],
        summary='Обновить акцию',
        request=PromotionUpdateRequest,
        responses={
            200: PromotionResponse,
            400: OpenApiResponse(response=DetailResponse, description='Ошибка валидации'),
            404: OpenApiResponse(response=DetailResponse, description='Не найдено'),
        },
    ),
    destroy=extend_schema(
        tags=['Promotions'],
        summary='Удалить акцию',
        responses={204: OpenApiResponse(description='Удалено')},
    ),
)
class PromotionViewSet(viewsets.ModelViewSet):
    queryset = Promotion.objects.prefetch_related('dishes', 'categories').all()
    http_method_names = ['get', 'post', 'patch', 'delete']

    def get_permissions(self):
        if self.action in ('create', 'partial_update', 'destroy'):
            return [IsAdmin()]
        return [AllowAny()]

    def get_serializer_class(self):
        if self.action == 'create':
            return PromotionCreateRequest
        if self.action == 'partial_update':
            return PromotionUpdateRequest
        return PromotionResponse
