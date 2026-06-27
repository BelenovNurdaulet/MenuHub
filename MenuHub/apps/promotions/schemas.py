from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema, extend_schema_view

from MenuHub.core.http.serializers import DetailResponse
from .serializers import PromotionCreateRequest, PromotionListResponse, PromotionResponse, PromotionUpdateRequest

promotion_schema = extend_schema_view(
    list=extend_schema(
        tags=['Promotions'],
        summary='Список акций',
        parameters=[
            OpenApiParameter('lang', str, description='Язык ответа', required=False, enum=['ru', 'kz', 'en']),
            OpenApiParameter(
                'search', str,
                description='Поиск по заголовку и описанию (ru / kz / en)',
                required=False,
            ),
            OpenApiParameter('page', int, description='Номер страницы', required=False),
            OpenApiParameter('pageSize', int, description='Элементов на странице (макс. 100)', required=False),
        ],
        responses={200: PromotionListResponse(many=True)},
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
