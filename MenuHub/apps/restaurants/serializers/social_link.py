from rest_framework import serializers

from ..models import RestaurantSocialLink


class SocialLinkResponse(serializers.ModelSerializer):
    class Meta:
        model = RestaurantSocialLink
        fields = ['platform', 'url', 'description']


class SocialLinkItemRequest(serializers.ModelSerializer):
    class Meta:
        model = RestaurantSocialLink
        fields = ['platform', 'url', 'description']


class SocialLinkBulkUpdateRequest(serializers.Serializer):
    items = SocialLinkItemRequest(many=True)

    def validate_items(self, items):
        platforms = [item['platform'] for item in items]
        if len(platforms) != len(set(platforms)):
            raise serializers.ValidationError('Платформа не должна повторяться.')
        return items


def ordered_social_links(restaurant):
    """Строки соцсетей ресторана в порядке RestaurantSocialLink.Platform.choices."""
    items_by_platform = {item.platform: item for item in restaurant.social_links.all()}
    return [
        items_by_platform[platform]
        for platform, _ in RestaurantSocialLink.Platform.choices
        if platform in items_by_platform
    ]
