from django.db import models

from MenuHub.core.models import BaseModel


class RestaurantSocialLink(BaseModel):
    class Platform(models.TextChoices):
        INSTAGRAM = 'instagram', 'Instagram'
        GEOLOCATION = 'geolocation', 'Геопозиция'
        FACEBOOK = 'facebook', 'Facebook'
        WEBSITE = 'website', 'Сайт'
        YOUTUBE = 'youtube', 'YouTube'

    restaurant = models.ForeignKey(
        'restaurants.Restaurant',
        on_delete=models.CASCADE,
        related_name='social_links',
    )

    platform = models.CharField(max_length=20, choices=Platform.choices)
    url = models.URLField(max_length=500, blank=True)
    description = models.CharField(max_length=255, blank=True)

    class Meta:
        unique_together = [('restaurant', 'platform')]
        verbose_name = 'Restaurant Social Link'

    def __str__(self):
        return f'{self.restaurant} — {self.platform}'
