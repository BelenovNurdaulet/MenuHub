from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema, extend_schema_view

from MenuHub.core.http.serializers import DetailResponse
from ..models import TagCode
from ..serializers import DishVariantCreateRequest, DishVariantResponse, DishVariantUpdateRequest

_TAG_CHOICES = [slug for slug, _ in TagCode.choices]

dish_variant_schema = extend_schema_view(
    list=extend_schema(
        tags=['Dish Variants'],
        summary='Список вариантов блюд',
        parameters=[
            OpenApiParameter('lang', str, description='Язык ответа', required=False, enum=['ru', 'kz', 'en']),
            OpenApiParameter(name='dish', description='Фильтр по ID блюда', required=False, type=int),
            OpenApiParameter(
                'tag', str,
                description='Фильтр по тегу',
                required=False,
                enum=_TAG_CHOICES,
            ),
        ],
        responses={200: DishVariantResponse(many=True)},
    ),
    create=extend_schema(
        tags=['Dish Variants'],
        summary='Добавить вариант блюда',
        request=DishVariantCreateRequest,
        responses={
            201: DishVariantResponse,
            400: OpenApiResponse(response=DetailResponse, description='Ошибка валидации'),
        },
    ),
    retrieve=extend_schema(
        tags=['Dish Variants'],
        summary='Получить вариант блюда',
        responses={
            200: DishVariantResponse,
            404: OpenApiResponse(response=DetailResponse, description='Не найдено'),
        },
    ),
    partial_update=extend_schema(
        tags=['Dish Variants'],
        summary='Обновить вариант блюда',
        request=DishVariantUpdateRequest,
        responses={
            200: DishVariantResponse,
            400: OpenApiResponse(response=DetailResponse, description='Ошибка валидации'),
            404: OpenApiResponse(response=DetailResponse, description='Не найдено'),
        },
    ),
    destroy=extend_schema(
        tags=['Dish Variants'],
        summary='Удалить вариант блюда',
        responses={204: OpenApiResponse(description='Удалено')},
    ),
)
