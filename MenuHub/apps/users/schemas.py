from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema, extend_schema_view

from MenuHub.core.http.serializers import DetailResponse
from .serializers import (
    BulkDeleteResponse,
    BulkStatusResponse,
    BulkUserIdsRequest,
    BulkUserStatusRequest,
    SetPasswordRequest,
    UserCreateRequest,
    UserListResponse,
    UserResponse,
    UserUpdateRequest,
)

user_schema = extend_schema_view(
    list=extend_schema(
        tags=['Users'],
        summary='Список пользователей',
        description='Возвращает постраничный список пользователей системы.',
        parameters=[
            OpenApiParameter('search', str, description='Поиск по username, имени или фамилии', required=False),
            OpenApiParameter(
                'role', str,
                description='Фильтр по роли (superadmin, admin, waiter)', required=False,
            ),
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
        description=(
            'Частичное обновление данных пользователя.\n\n'
            'У первого суперадмина системы нельзя сменить роль или деактивировать его.'
        ),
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
        description='Удаляет пользователя по `id`. Первого суперадмина системы удалить нельзя.',
        responses={
            204: OpenApiResponse(description='Пользователь удалён'),
            403: OpenApiResponse(response=DetailResponse, description='Попытка удалить первого суперадмина'),
            404: OpenApiResponse(response=DetailResponse, description='Пользователь не найден'),
        },
    ),
)

global_user_schema = extend_schema_view(
    list=extend_schema(
        tags=['Users'],
        summary='Список всех пользователей (суперадмин)',
        description=(
            'Возвращает постраничный список пользователей по всем ресторанам. '
            'Доступно только суперадмину.'
        ),
        parameters=[
            OpenApiParameter('search', str, description='Поиск по username, имени или фамилии', required=False),
            OpenApiParameter('role', str, description='Фильтр по роли (superadmin, admin, waiter)', required=False),
            OpenApiParameter(
                'restaurant_id', int,
                description='Фильтр по ресторану. Если не передан — возвращаются пользователи всех ресторанов.',
                required=False,
            ),
            OpenApiParameter('page', int, description='Номер страницы', required=False),
            OpenApiParameter('pageSize', int, description='Элементов на странице (макс. 100)', required=False),
        ],
        responses={200: UserListResponse(many=True)},
    ),
    retrieve=extend_schema(
        tags=['Users'],
        summary='Получить пользователя (суперадмин)',
        description='Возвращает данные пользователя по `id` из любого ресторана. Доступно только суперадмину.',
        responses={
            200: UserResponse,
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

bulk_delete_schema = extend_schema(
    tags=['Users'],
    summary='Массовое удаление пользователей',
    description=(
        'Удаляет несколько пользователей по списку `id`. '
        'Первый суперадмин системы и id вне зоны видимости пропускаются (см. `skipped_ids`).'
    ),
    request=BulkUserIdsRequest,
    responses={
        200: BulkDeleteResponse,
        400: OpenApiResponse(response=DetailResponse, description='Ошибка валидации'),
    },
)

bulk_status_schema = extend_schema(
    tags=['Users'],
    summary='Массовая смена статуса пользователей',
    description=(
        'Активирует/деактивирует несколько пользователей по списку `id`. '
        'Первого суперадмина деактивировать нельзя — он пропускается (см. `skipped_ids`).'
    ),
    request=BulkUserStatusRequest,
    responses={
        200: BulkStatusResponse,
        400: OpenApiResponse(response=DetailResponse, description='Ошибка валидации'),
    },
)
