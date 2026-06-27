from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema, extend_schema_view

from MenuHub.serializers import DetailResponse
from .serializers import (
    DishCreateRequest, DishResponse, DishUpdateRequest,
    DishVariantCreateRequest, DishVariantResponse, DishVariantUpdateRequest,
)

dish_schema = extend_schema_view(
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

dish_variant_schema = extend_schema_view(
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
