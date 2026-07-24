from drf_spectacular.utils import OpenApiResponse, extend_schema

from MenuHub.core.http.serializers import DetailResponse
from ..serializers import WorkingHoursBulkUpdateRequest, WorkingHoursResponse

working_hours_get_schema = extend_schema(
    tags=['Restaurant Working Hours'],
    summary='Получить график работы (7 дней недели)',
    responses={200: WorkingHoursResponse(many=True)},
)

working_hours_patch_schema = extend_schema(
    tags=['Restaurant Working Hours'],
    summary='Обновить график работы',
    request=WorkingHoursBulkUpdateRequest,
    responses={
        200: WorkingHoursResponse(many=True),
        400: OpenApiResponse(response=DetailResponse, description='Ошибка валидации'),
    },
)
