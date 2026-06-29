from rest_framework import serializers

from MenuHub.core.i18n.lang import localized
from ..models import DishVariant, Tag

NAME_LANG_FIELDS = ['name_ru', 'name_kz', 'name_en']
NUTRITION_FIELDS = ['calories', 'proteins', 'fats', 'carbohydrates', 'weight']


class DishVariantListResponse(serializers.ModelSerializer):
    name = serializers.SerializerMethodField()
    tags = serializers.SlugRelatedField(many=True, slug_field='slug', read_only=True)

    def get_name(self, obj):
        return localized(obj, 'name', self.context.get('lang', 'ru'))

    class Meta:
        model = DishVariant
        fields = ['id', 'name', 'price', 'tags', 'is_available', 'sort_order']
        read_only_fields = ['id']


class DishVariantResponse(serializers.ModelSerializer):
    tags = serializers.SlugRelatedField(many=True, slug_field='slug', read_only=True)

    class Meta:
        model = DishVariant
        fields = ['id', *NAME_LANG_FIELDS, 'price', *NUTRITION_FIELDS, 'tags', 'is_available', 'sort_order']
        read_only_fields = ['id']


class DishVariantCreateRequest(serializers.ModelSerializer):
    tags = serializers.SlugRelatedField(
        many=True,
        slug_field='slug',
        queryset=Tag.objects.all(),
        required=False,
    )

    class Meta:
        model = DishVariant
        fields = ['dish', *NAME_LANG_FIELDS, 'price', *NUTRITION_FIELDS, 'tags', 'is_available', 'sort_order']


class DishVariantUpdateRequest(serializers.ModelSerializer):
    tags = serializers.SlugRelatedField(
        many=True,
        slug_field='slug',
        queryset=Tag.objects.all(),
        required=False,
    )

    class Meta:
        model = DishVariant
        fields = [*NAME_LANG_FIELDS, 'price', *NUTRITION_FIELDS, 'tags', 'is_available', 'sort_order']
