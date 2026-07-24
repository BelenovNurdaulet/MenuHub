from drf_spectacular.utils import OpenApiResponse, extend_schema

from MenuHub.apps.users.serializers import UserResponse
from MenuHub.core.http.serializers import DetailResponse
from .serializers import LoginRequest

login_schema = extend_schema(
    tags=['Auth'],
    summary='Вход в систему',
    description=(
        'Аутентифицирует пользователя и устанавливает '
        '**HttpOnly cookies**: `access_token` (1 час) и `refresh_token` (7 дней).\n\n'
        'Токены **не возвращаются в теле ответа** - они передаются браузеру через cookies.'
    ),
    request=LoginRequest,
    responses={
        200: UserResponse,
        401: OpenApiResponse(
            response=DetailResponse,
            description='Неверный логин/пароль, пользователь или ресторан отключены',
        ),
    },
)

refresh_schema = extend_schema(
    tags=['Auth'],
    summary='Обновление access токена',
    description=(
        'Читает `refresh_token` из **HttpOnly cookie**, '
        'выдаёт новую пару токенов и обновляет cookies.\n\n'
        'Тело запроса не требуется.'
    ),
    request=None,
    responses={
        200: DetailResponse,
        401: OpenApiResponse(response=DetailResponse, description='Refresh токен отсутствует или истёк'),
    },
)

me_schema = extend_schema(
    tags=['Auth'],
    summary='Текущий пользователь',
    description='Возвращает данные аутентифицированного пользователя. Требует `access_token` cookie.',
    responses={
        200: UserResponse,
        401: OpenApiResponse(response=DetailResponse, description='Не аутентифицирован'),
        403: OpenApiResponse(response=DetailResponse, description='Ресторан пользователя отключён'),
    },
)

logout_schema = extend_schema(
    tags=['Auth'],
    summary='Выход из системы',
    description=(
        'Помещает `refresh_token` из cookie в чёрный список и удаляет оба cookies.\n\n'
        'Тело запроса не требуется.'
    ),
    request=None,
    responses={
        204: OpenApiResponse(description='Успешный выход'),
        401: OpenApiResponse(response=DetailResponse, description='Не аутентифицирован'),
    },
)
