from drf_spectacular.utils import OpenApiResponse, extend_schema

from MenuHub.core.http.serializers import DetailResponse
from ..serializers import SocialLinkBulkUpdateRequest, SocialLinkResponse

social_links_get_schema = extend_schema(
    tags=['Restaurant Social Links'],
    summary='Получить ссылки на сайт и соцсети (5 платформ)',
    responses={200: SocialLinkResponse(many=True)},
)

social_links_patch_schema = extend_schema(
    tags=['Restaurant Social Links'],
    summary='Обновить ссылки на сайт и соцсети',
    request=SocialLinkBulkUpdateRequest,
    responses={
        200: SocialLinkResponse(many=True),
        400: OpenApiResponse(response=DetailResponse, description='Ошибка валидации'),
    },
)
