from drf_spectacular.utils import OpenApiResponse, extend_schema

from MenuHub.core.http.serializers import DetailResponse
from ..serializers import DishScheduleBulkUpdateRequest, DishScheduleResponse

dish_schedule_get_schema = extend_schema(
    tags=['Dish Schedule'],
    summary='Получить расписание доступности блюда (7 дней недели)',
    responses={
        200: DishScheduleResponse(many=True),
        404: OpenApiResponse(response=DetailResponse, description='Блюдо не найдено'),
    },
)

dish_schedule_patch_schema = extend_schema(
    tags=['Dish Schedule'],
    summary='Обновить расписание доступности блюда',
    request=DishScheduleBulkUpdateRequest,
    responses={
        200: DishScheduleResponse(many=True),
        400: OpenApiResponse(response=DetailResponse, description='Ошибка валидации'),
        404: OpenApiResponse(response=DetailResponse, description='Блюдо не найдено'),
    },
)
