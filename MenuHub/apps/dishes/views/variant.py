from rest_framework import viewsets
from rest_framework.permissions import AllowAny

from MenuHub.core.cache.public import refresh_restaurant_public_cache
from MenuHub.core.http.permissions import IsAdmin
from MenuHub.core.i18n.lang import get_lang
from ..models import DishVariant
from ..schemas import dish_variant_schema
from ..serializers import DishVariantCreateRequest, DishVariantResponse, DishVariantUpdateRequest


@dish_variant_schema
class DishVariantViewSet(viewsets.ModelViewSet):
    http_method_names = ['get', 'post', 'patch', 'delete']

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx['lang'] = get_lang(self.request)
        return ctx

    def get_queryset(self):
        restaurant = getattr(self.request, 'restaurant', None)
        if restaurant is None:
            return DishVariant.objects.none()
        qs = (
            DishVariant.objects
            .filter(dish__restaurant=restaurant)
            .select_related('dish')
            .order_by('dish_id', 'sort_order')
        )
        dish_id = self.request.query_params.get('dish')
        if dish_id:
            qs = qs.filter(dish_id=dish_id)
        return qs

    def get_permissions(self):
        if self.action in ('create', 'partial_update', 'destroy'):
            return [IsAdmin()]
        return [AllowAny()]

    def get_serializer_class(self):
        if self.action == 'create':
            return DishVariantCreateRequest
        if self.action == 'partial_update':
            return DishVariantUpdateRequest
        return DishVariantResponse

    def perform_create(self, serializer):
        instance = serializer.save()
        refresh_restaurant_public_cache(instance.dish.restaurant)

    def perform_update(self, serializer):
        instance = serializer.save()
        refresh_restaurant_public_cache(instance.dish.restaurant)

    def perform_destroy(self, instance):
        restaurant = instance.dish.restaurant
        instance.delete()
        refresh_restaurant_public_cache(restaurant)
