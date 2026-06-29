from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from MenuHub.core.models import BaseModel


class RestaurantSettings(BaseModel):
    restaurant = models.OneToOneField(
        'restaurants.Restaurant',
        on_delete=models.CASCADE,
        related_name='settings',
    )

    is_russian_enabled = models.BooleanField(default=True)
    is_kazakh_enabled = models.BooleanField(default=True)
    is_english_enabled = models.BooleanField(default=False)

    service_charge_percent = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )

    class Meta:
        verbose_name = 'Restaurant Settings'
