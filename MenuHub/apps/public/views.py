from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from MenuHub.apps.restaurants.models import Restaurant
from MenuHub.core.cache.public import get_cached_menu, get_cached_profile, refresh_restaurant_public_cache


def _not_found() -> Response:
    return Response({'detail': 'Ресторан не найден.'}, status=status.HTTP_404_NOT_FOUND)


def _get_active_restaurant(slug: str) -> Restaurant | None:
    return Restaurant.objects.filter(slug=slug, is_active=True).first()


def _cached_response(payload: dict) -> Response:
    response = Response(payload)
    # Заголовки на будущее — сейчас их никто перед Django не читает (Nginx работает
    # без proxy_cache, см. nginx/nginx.conf), но payload уже готов к тому, чтобы
    # добавить Nginx cache или CDN конфигом, без переработки эндпоинта.
    response['Cache-Control'] = 'public, max-age=60'
    return response


class PublicRestaurantProfileView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'public_read'

    def get(self, request, slug: str):
        restaurant = _get_active_restaurant(slug)
        if restaurant is None:
            return _not_found()

        payload = get_cached_profile(restaurant.id)
        if payload is None:
            refresh_restaurant_public_cache(restaurant)
            payload = get_cached_profile(restaurant.id)
        return _cached_response(payload)


class PublicRestaurantMenuView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'public_read'

    def get(self, request, slug: str):
        restaurant = _get_active_restaurant(slug)
        if restaurant is None:
            return _not_found()

        payload = get_cached_menu(restaurant.id)
        if payload is None:
            refresh_restaurant_public_cache(restaurant)
            payload = get_cached_menu(restaurant.id)
        return _cached_response(payload)
