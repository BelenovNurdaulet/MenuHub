from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema, extend_schema_view

from MenuHub.core.http.serializers import DetailResponse
from .serializers import SetPasswordRequest, UserCreateRequest, UserListResponse, UserResponse, UserUpdateRequest

user_schema = extend_schema_view(
    list=extend_schema(
        tags=['Users'],
        summary='Список пользователей',
        description='Возвращает постраничный список пользователей системы.',
        parameters=[
            OpenApiParameter('search', str, description='Поиск по username, имени или фамилии', required=False),
            OpenApiParameter('page', int, description='Номер страницы', required=False),
            OpenApiParameter('pageSize', int, description='Элементов на странице (макс. 100)', required=False),
        ],
        responses={200: UserListResponse(many=True)},
    ),
    create=extend_schema(
        tags=['Users'],
        summary='Создать пользователя',
        description='Создаёт нового пользователя. Пароль хэшируется автоматически.',
        request=UserCreateRequest,
        responses={
            201: UserResponse,
            400: OpenApiResponse(response=DetailResponse, description='Ошибка валидации'),
        },
    ),
    retrieve=extend_schema(
        tags=['Users'],
        summary='Получить пользователя',
        description='Возвращает данные пользователя по `id`, включая даты создания и обновления.',
        responses={
            200: UserResponse,
            404: OpenApiResponse(response=DetailResponse, description='Пользователь не найден'),
        },
    ),
    partial_update=extend_schema(
        tags=['Users'],
        summary='Обновить пользователя',
        description='Частичное обновление данных пользователя.',
        request=UserUpdateRequest,
        responses={
            200: UserResponse,
            400: OpenApiResponse(response=DetailResponse, description='Ошибка валидации'),
            404: OpenApiResponse(response=DetailResponse, description='Пользователь не найден'),
        },
    ),
    destroy=extend_schema(
        tags=['Users'],
        summary='Удалить пользователя',
        description='Удаляет пользователя по `id`.',
        responses={
            204: OpenApiResponse(description='Пользователь удалён'),
            404: OpenApiResponse(response=DetailResponse, description='Пользователь не найден'),
        },
    ),
)

set_password_schema = extend_schema(
    tags=['Users'],
    summary='Сменить пароль пользователя',
    request=SetPasswordRequest,
    responses={
        204: OpenApiResponse(description='Пароль изменён'),
        404: OpenApiResponse(response=DetailResponse, description='Пользователь не найден'),
    },
)
