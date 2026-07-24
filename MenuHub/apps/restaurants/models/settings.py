from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from MenuHub.core.models import BaseModel


class RestaurantSettings(BaseModel):
    class MenuDisplayMode(models.TextChoices):
        GRID = 'grid', 'Сетка'
        LIST = 'list', 'Список'

    class AgeRestriction(models.TextChoices):
        NONE = 'none', 'Без ограничений'
        EIGHTEEN_PLUS = '18+', '18+'
        TWENTY_ONE_PLUS = '21+', '21+'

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
    require_service_charge_consent = models.BooleanField(default=False)

    logo = models.ImageField(upload_to='restaurants/logos/', blank=True, null=True)

    city = models.CharField(max_length=100, blank=True)

    address_ru = models.TextField(blank=True)
    address_kz = models.TextField(blank=True)
    address_en = models.TextField(blank=True)

    description_ru = models.TextField(blank=True)
    description_kz = models.TextField(blank=True)
    description_en = models.TextField(blank=True)

    wifi_name = models.CharField(max_length=100, blank=True)
    wifi_password = models.CharField(max_length=100, blank=True)

    menu_display_mode = models.CharField(
        max_length=10,
        choices=MenuDisplayMode.choices,
        default=MenuDisplayMode.GRID,
    )
    is_grid_masonry_enabled = models.BooleanField(default=False)
    is_list_mixing_enabled = models.BooleanField(default=False)

    age_restriction = models.CharField(
        max_length=10,
        choices=AgeRestriction.choices,
        default=AgeRestriction.NONE,
    )

    class Meta:
        verbose_name = 'Restaurant Settings'
