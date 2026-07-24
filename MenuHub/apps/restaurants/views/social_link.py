from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from MenuHub.core.cache.public import refresh_restaurant_public_cache
from MenuHub.core.http.permissions import IsAdmin
from ..models import RestaurantSocialLink
from ..schemas import social_links_get_schema, social_links_patch_schema
from ..serializers import SocialLinkBulkUpdateRequest, SocialLinkResponse
from ..serializers.social_link import ordered_social_links


def ensure_social_links(restaurant):
    existing_platforms = set(
        RestaurantSocialLink.objects.filter(restaurant=restaurant).values_list('platform', flat=True)
    )
    missing = [
        RestaurantSocialLink(restaurant=restaurant, platform=platform)
        for platform, _ in RestaurantSocialLink.Platform.choices
        if platform not in existing_platforms
    ]
    if missing:
        RestaurantSocialLink.objects.bulk_create(missing)


class RestaurantSocialLinksView(APIView):

    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsAdmin()]

    def _get_restaurant(self, request):
        restaurant = getattr(request, 'restaurant', None)
        if restaurant is None:
            return None, Response(
                {'detail': 'Ресторан не определён.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return restaurant, None

    @social_links_get_schema
    def get(self, request, restaurant_id=None):
        restaurant, err = self._get_restaurant(request)
        if err:
            return err
        ensure_social_links(restaurant)
        return Response(SocialLinkResponse(ordered_social_links(restaurant), many=True).data)

    @social_links_patch_schema
    def patch(self, request, restaurant_id=None):
        restaurant, err = self._get_restaurant(request)
        if err:
            return err
        serializer = SocialLinkBulkUpdateRequest(data=request.data)
        serializer.is_valid(raise_exception=True)
        for item in serializer.validated_data['items']:
            item = dict(item)
            platform = item.pop('platform')
            RestaurantSocialLink.objects.update_or_create(
                restaurant=restaurant, platform=platform, defaults=item,
            )
        refresh_restaurant_public_cache(restaurant)
        return Response(SocialLinkResponse(ordered_social_links(restaurant), many=True).data)
