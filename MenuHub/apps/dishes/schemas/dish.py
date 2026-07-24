from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema, extend_schema_view

from MenuHub.core.http.serializers import DetailResponse
from ..models import MarketingLabelCode, TagCode
from ..serializers import DishCreateRequest, DishResponse, DishUpdateRequest

_TAG_CHOICES = [slug for slug, _ in TagCode.choices]
_MARKETING_LABEL_CHOICES = [slug for slug, _ in MarketingLabelCode.choices]

dish_schema = extend_schema_view(
    list=extend_schema(
        tags=['Dishes'],
        summary='Список блюд',
        parameters=[
            OpenApiParameter('lang', str, description='Язык ответа', required=False, enum=['ru', 'kz', 'en']),
            OpenApiParameter(
                'search', str,
                description='Поиск по названию и описанию (ru / kz / en)',
                required=False,
            ),
            OpenApiParameter(
                'tag', str,
                description=f'Фильтр по тегу-характеристике. Доступные: {", ".join(_TAG_CHOICES)}',
                required=False,
                enum=_TAG_CHOICES,
            ),
            OpenApiParameter(
                'marketing_label', str,
                description=(
                    'Фильтр по маркетинговому ярлыку. '
                    f'Доступные: {", ".join(_MARKETING_LABEL_CHOICES)}'
                ),
                required=False,
                enum=_MARKETING_LABEL_CHOICES,
            ),
            OpenApiParameter('page', int, description='Номер страницы', required=False),
            OpenApiParameter('pageSize', int, description='Элементов на странице (макс. 100)', required=False),
        ],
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
