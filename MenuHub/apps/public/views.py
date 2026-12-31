from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from MenuHub.apps.restaurants.models import Restaurant, RestaurantSettings
from MenuHub.apps.tables.models import Table
from MenuHub.core.cache.public import get_cached_menu, get_cached_profile, refresh_restaurant_public_cache
from MenuHub.core.http.throttling import PublicReadThrottle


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
    throttle_classes = [PublicReadThrottle]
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
    throttle_classes = [PublicReadThrottle]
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


class PublicTableView(APIView):
    """
    Резолв QR-кода стола (/:slug/t/:token на клиенте) — говорит клиенту, к какому
    ресторану/столу привязан токен и какой у этого стола эффективный сервисный сбор
    (TableGroup.service_charge_percent, если group.use_restaurant_fee=False, иначе
    дефолтный ресторанный). Сознательно не кешируется в Redis (единичный lookup по
    уникальному индексу token — дешевле, чем усложнение инвалидации кеша при смене
    группы/сбора стола) и не завязан на public-кеш профиля/меню.
    """
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'public_table_lookup'

    def get(self, request, token: str):
        table = (
            Table.objects
            .select_related('restaurant', 'group')
            .filter(token=token, is_active=True, restaurant__is_active=True)
            .first()
        )
        if table is None:
            return Response({'detail': 'Стол не найден.'}, status=status.HTTP_404_NOT_FOUND)

        group = table.group
        if group.use_restaurant_fee or group.service_charge_percent is None:
            settings, _ = RestaurantSettings.objects.get_or_create(restaurant=table.restaurant)
            service_charge_percent = settings.service_charge_percent
        else:
            service_charge_percent = group.service_charge_percent

        return Response({
            'restaurant_id': table.restaurant_id,
            'restaurant_slug': table.restaurant.slug,
            'table_number': table.number,
            'service_charge_percent': (
                str(service_charge_percent) if service_charge_percent is not None else None
            ),
        })
