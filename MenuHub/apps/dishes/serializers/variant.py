from rest_framework import serializers

from MenuHub.core.i18n.lang import localized
from ..models import Dish, DishVariant

NAME_LANG_FIELDS = ['name_ru', 'name_kz', 'name_en']
PRICE_FIELDS = ['price', 'price_unit', 'amount_value', 'amount_unit']


class DishVariantListResponse(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()

    def get_name(self, obj):
        return localized(obj, 'name', self.context.get('lang', 'ru'))

    class Meta:
        model = DishVariant
        fields = ['id', 'name', *PRICE_FIELDS, 'sort_order']
        read_only_fields = ['id']


class DishVariantResponse(serializers.ModelSerializer):
    class Meta:
        model = DishVariant
        fields = ['id', *NAME_LANG_FIELDS, *PRICE_FIELDS, 'sort_order']
        read_only_fields = ['id']


class DishVariantCreateRequest(serializers.ModelSerializer):
    class Meta:
        model = DishVariant
        fields = ['dish', *NAME_LANG_FIELDS, *PRICE_FIELDS, 'sort_order']

    def get_fields(self):
        fields = super().get_fields()
        request = self.context.get('request')
        restaurant = getattr(request, 'restaurant', None) if request else None
        # Без ресторана в контексте не разрешаем ни одного блюда, а не все сразу.
        fields['dish'].queryset = (
            Dish.objects.filter(restaurant=restaurant) if restaurant is not None else Dish.objects.none()
        )
        return fields


class DishVariantUpdateRequest(serializers.ModelSerializer):
    class Meta:
        model = DishVariant
        fields = [*NAME_LANG_FIELDS, *PRICE_FIELDS, 'sort_order']
