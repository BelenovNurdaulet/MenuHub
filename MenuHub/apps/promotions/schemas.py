from drf_spectacular.utils import OpenApiResponse, extend_schema, extend_schema_view

from MenuHub.serializers import DetailResponse
from .serializers import PromotionCreateRequest, PromotionResponse, PromotionUpdateRequest

promotion_schema = extend_schema_view(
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
