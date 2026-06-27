from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema, extend_schema_view

from MenuHub.serializers import DetailResponse
from ..models import TagCode
from ..serializers import DishVariantCreateRequest, DishVariantResponse, DishVariantUpdateRequest

_TAG_CHOICES = [slug for slug, _ in TagCode.choices]

dish_variant_schema = extend_schema_view(
    list=extend_schema(
        tags=['Dish Variants'],
        summary='РЎРїРёСЃРѕРє РІР°СЂРёР°РЅС‚РѕРІ Р±Р»СЋРґ',
        parameters=[
            OpenApiParameter(name='dish', description='Р¤РёР»СЊС‚СЂ РїРѕ ID Р±Р»СЋРґР°', required=False, type=int),
            OpenApiParameter(
                'tag', str,
                description='Р¤РёР»СЊС‚СЂ РїРѕ С‚РµРіСѓ',
                required=False,
                enum=_TAG_CHOICES,
            ),
        ],
        responses={200: DishVariantResponse(many=True)},
    ),
    create=extend_schema(
        tags=['Dish Variants'],
        summary='Р”РѕР±Р°РІРёС‚СЊ РІР°СЂРёР°РЅС‚ Р±Р»СЋРґР°',
        request=DishVariantCreateRequest,
        responses={
            201: DishVariantResponse,
            400: OpenApiResponse(response=DetailResponse, description='РћС€РёР±РєР° РІР°Р»РёРґР°С†РёРё'),
        },
    ),
    retrieve=extend_schema(
        tags=['Dish Variants'],
        summary='РџРѕР»СѓС‡РёС‚СЊ РІР°СЂРёР°РЅС‚ Р±Р»СЋРґР°',
        responses={
            200: DishVariantResponse,
            404: OpenApiResponse(response=DetailResponse, description='РќРµ РЅР°Р№РґРµРЅРѕ'),
        },
    ),
    partial_update=extend_schema(
        tags=['Dish Variants'],
        summary='РћР±РЅРѕРІРёС‚СЊ РІР°СЂРёР°РЅС‚ Р±Р»СЋРґР°',
        request=DishVariantUpdateRequest,
        responses={
            200: DishVariantResponse,
            400: OpenApiResponse(response=DetailResponse, description='РћС€РёР±РєР° РІР°Р»РёРґР°С†РёРё'),
            404: OpenApiResponse(response=DetailResponse, description='РќРµ РЅР°Р№РґРµРЅРѕ'),
        },
    ),
    destroy=extend_schema(
        tags=['Dish Variants'],
        summary='РЈРґР°Р»РёС‚СЊ РІР°СЂРёР°РЅС‚ Р±Р»СЋРґР°',
        responses={204: OpenApiResponse(description='РЈРґР°Р»РµРЅРѕ')},
    ),
)

