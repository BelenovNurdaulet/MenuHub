from drf_spectacular.utils import OpenApiResponse, extend_schema

from MenuHub.serializers import DetailResponse
from .serializers import SettingsResponse, SettingsUpdateRequest

get_schema = extend_schema(
    tags=['Settings'],
    summary='Настройки языков меню',
    responses={200: SettingsResponse},
)

patch_schema = extend_schema(
    tags=['Settings'],
    summary='Обновить настройки языков',
    request=SettingsUpdateRequest,
    responses={
        200: SettingsResponse,
        400: OpenApiResponse(response=DetailResponse, description='Ошибка валидации'),
    },
)
