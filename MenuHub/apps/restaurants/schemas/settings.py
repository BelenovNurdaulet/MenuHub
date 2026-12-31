from drf_spectacular.utils import OpenApiResponse, extend_schema

from MenuHub.core.http.serializers import DetailResponse
from ..serializers import SettingsResponse, SettingsUpdateRequest

get_schema = extend_schema(
    tags=['Restaurant Settings'],
    summary='Получить настройки ресторана',
    description='`wifi_name` и `wifi_password` возвращаются только сотрудникам этого ресторана.',
    responses={200: SettingsResponse},
)

patch_schema = extend_schema(
    tags=['Restaurant Settings'],
    summary='Обновить настройки ресторана',
    request=SettingsUpdateRequest,
    responses={
        200: SettingsResponse,
        400: OpenApiResponse(response=DetailResponse, description='Ошибка валидации'),
    },
)
