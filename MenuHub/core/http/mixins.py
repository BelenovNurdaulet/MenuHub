from MenuHub.core.cache.public import refresh_restaurant_public_cache


class TenantViewSetMixin:
    """
    Примесь для ViewSet-ов, работающих в контексте конкретного ресторана.

    - get_queryset() автоматически фильтрует по request.restaurant
    - perform_create()/perform_update()/perform_destroy() сохраняют объект
      (perform_create — с restaurant=request.restaurant) и перезаписывают публичный
      кеш ресторана (см. core/cache/public.py) — большинство моделей, использующих
      этот миксин (Menu, Dish, Promotion, RestaurantContact), входят в агрегированный
      публичный payload меню/профиля.

    Модель должна иметь поле ForeignKey на Restaurant с именем 'restaurant'.
    """

    def get_queryset(self):
        qs = super().get_queryset()
        restaurant = getattr(self.request, 'restaurant', None)
        if restaurant is None:
            return qs.none()
        return qs.filter(restaurant=restaurant)

    def perform_create(self, serializer):
        serializer.save(restaurant=self.request.restaurant)
        refresh_restaurant_public_cache(self.request.restaurant)

    def perform_update(self, serializer):
        serializer.save()
        refresh_restaurant_public_cache(self.request.restaurant)

    def perform_destroy(self, instance):
        instance.delete()
        refresh_restaurant_public_cache(self.request.restaurant)
