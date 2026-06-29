import re
import uuid

from django.http import JsonResponse

# URL-сегменты, которые не являются UUID ресторана
_NON_TENANT_SEGMENTS = frozenset({'auth', 'restaurants', 'schema', 'docs'})
_UUID_SEGMENT_RE = re.compile(
    r'^/api/([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})(?:/|$)',
    re.IGNORECASE,
)
_WORD_SEGMENT_RE = re.compile(r'^/api/([^/]+)(?:/|$)')


class TenantMiddleware:
    """
    Определяет текущий ресторан по UUID в URL /api/<restaurant_id>/...
    и устанавливает request.restaurant.

    Глобальные маршруты /api/auth/, /api/restaurants/, /api/schema/, /api/docs/
    не являются tenant-маршрутами — request.restaurant остаётся None.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.restaurant = None

        # Проверяем, не является ли это глобальным маршрутом
        word_match = _WORD_SEGMENT_RE.match(request.path)
        if word_match and word_match.group(1) in _NON_TENANT_SEGMENTS:
            return self.get_response(request)

        # Пытаемся извлечь UUID ресторана
        uuid_match = _UUID_SEGMENT_RE.match(request.path)
        if uuid_match:
            try:
                restaurant_id = uuid.UUID(uuid_match.group(1))
            except ValueError:
                return JsonResponse({'detail': 'Неверный формат UUID ресторана.'}, status=400)

            from MenuHub.apps.restaurants.models import Restaurant
            try:
                request.restaurant = Restaurant.objects.get(id=restaurant_id, is_active=True)
            except Restaurant.DoesNotExist:
                return JsonResponse(
                    {'detail': 'Ресторан не найден.'},
                    status=404,
                )

        return self.get_response(request)
