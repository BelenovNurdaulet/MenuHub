from django.conf import settings
from django.utils.crypto import constant_time_compare
from rest_framework.throttling import ScopedRateThrottle


class PublicReadThrottle(ScopedRateThrottle):
    """
    Лимит публичного меню по IP, кроме запросов сервера гостевого меню (Next.js): он ходит
    в API за всех гостей с одного адреса и подтверждает себя ключом SSR_INTERNAL_KEY.
    """

    def allow_request(self, request, view):
        key = settings.SSR_INTERNAL_KEY
        if key and constant_time_compare(request.headers.get('X-Internal-Key', ''), key):
            return True
        return super().allow_request(request, view)
