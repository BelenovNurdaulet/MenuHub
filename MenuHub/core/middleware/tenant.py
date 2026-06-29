import re

from django.http import JsonResponse

# URL-сегменты, которые не являются slug-ами ресторана
_NON_TENANT_SEGMENTS = frozenset({'auth', 'restaurants', 'schema', 'docs'})
_SLUG_RE = re.compile(r'^/api/([^/]+)(?:/|$)')


class TenantMiddleware:
    """
    Определяет текущий ресторан по slug в URL /api/<slug>/...
    и устанавливает request.restaurant.

    Запросы к /api/auth/, /api/restaurants/, /api/schema/, /api/docs/
    считаются глобальными — request.restaurant остаётся None.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.restaurant = None

        match = _SLUG_RE.match(request.path)
        if match:
            segment = match.group(1)
            if segment not in _NON_TENANT_SEGMENTS:
                from MenuHub.apps.restaurants.models import Restaurant
                try:
                    request.restaurant = Restaurant.objects.get(slug=segment, is_active=True)
                except Restaurant.DoesNotExist:
                    return JsonResponse(
                        {'detail': f"Ресторан '{segment}' не найден."},
                        status=404,
                    )

        return self.get_response(request)
