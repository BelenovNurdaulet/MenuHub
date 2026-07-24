from drf_spectacular.utils import OpenApiResponse, extend_schema, extend_schema_view

from MenuHub.core.http.serializers import DetailResponse
from ..serializers import ContactCreateRequest, ContactResponse, ContactUpdateRequest

contact_schema = extend_schema_view(
    list=extend_schema(
        tags=['Restaurant Contacts'],
        summary='Список контактов ресторана',
        responses={200: ContactResponse(many=True)},
    ),
    create=extend_schema(
        tags=['Restaurant Contacts'],
        summary='Добавить контакт',
        request=ContactCreateRequest,
        responses={
            201: ContactResponse,
            400: OpenApiResponse(response=DetailResponse, description='Ошибка валидации'),
        },
    ),
    retrieve=extend_schema(
        tags=['Restaurant Contacts'],
        summary='Получить контакт',
        responses={
            200: ContactResponse,
            404: OpenApiResponse(response=DetailResponse, description='Не найдено'),
        },
    ),
    partial_update=extend_schema(
        tags=['Restaurant Contacts'],
        summary='Обновить контакт',
        request=ContactUpdateRequest,
        responses={
            200: ContactResponse,
            400: OpenApiResponse(response=DetailResponse, description='Ошибка валидации'),
            404: OpenApiResponse(response=DetailResponse, description='Не найдено'),
        },
    ),
    destroy=extend_schema(
        tags=['Restaurant Contacts'],
        summary='Удалить контакт',
        responses={204: OpenApiResponse(description='Удалён')},
    ),
)
