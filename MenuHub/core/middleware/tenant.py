import re

from django.http import JsonResponse

_NON_TENANT_SEGMENTS = frozenset({'auth', 'restaurants', 'schema', 'docs', 'public'})
_INT_SEGMENT_RE = re.compile(r'^/api/(\d+)(?:/|$)')
_WORD_SEGMENT_RE = re.compile(r'^/api/([^/]+)(?:/|$)')


class TenantMiddleware:
    """
    Определяет текущий ресторан по целочисленному ID в URL /api/<restaurant_id>/...
    и устанавливает request.restaurant.

    Глобальные маршруты /api/auth/, /api/restaurants/, /api/schema/, /api/docs/,
    /api/public/ не являются tenant-маршрутами — request.restaurant остаётся None.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.restaurant = None

        word_match = _WORD_SEGMENT_RE.match(request.path)
        if word_match and word_match.group(1) in _NON_TENANT_SEGMENTS:
            return self.get_response(request)

        int_match = _INT_SEGMENT_RE.match(request.path)
        if int_match:
            restaurant_id = int(int_match.group(1))

            from MenuHub.apps.restaurants.models import Restaurant
            try:
                request.restaurant = Restaurant.objects.get(id=restaurant_id, is_active=True)
            except Restaurant.DoesNotExist:
                return JsonResponse(
                    {'detail': 'Ресторан не найден.'},
                    status=404,
                )

        return self.get_response(request)
