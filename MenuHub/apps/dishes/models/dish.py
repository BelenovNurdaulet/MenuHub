from django.db import models

from MenuHub.apps.categories.models import Category
from MenuHub.core.models import BaseModel
from .choices import AmountUnit, PriceUnit
from .tag import Tag
from .marketing_label import MarketingLabel


class Dish(BaseModel):
    restaurant = models.ForeignKey(
        'restaurants.Restaurant',
        on_delete=models.CASCADE,
        related_name='dishes',
    )

    name_ru = models.CharField(max_length=100)
    name_kz = models.CharField(max_length=100, blank=True)
    name_en = models.CharField(max_length=100, blank=True)

    description_ru = models.TextField(blank=True)
    description_kz = models.TextField(blank=True)
    description_en = models.TextField(blank=True)

    composition_ru = models.TextField(blank=True)
    composition_kz = models.TextField(blank=True)
    composition_en = models.TextField(blank=True)

    categories = models.ManyToManyField(Category, related_name='dishes')
    tags = models.ManyToManyField(Tag, related_name='dishes', blank=True)
    marketing_labels = models.ManyToManyField(MarketingLabel, related_name='dishes', blank=True)

    image = models.ImageField(upload_to='dishes/', blank=True, null=True)

    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    price_unit = models.CharField(
        max_length=20, choices=PriceUnit.choices, null=True, blank=True,
    )

    amount_value = models.DecimalField(max_digits=7, decimal_places=2, null=True, blank=True)
    amount_unit = models.CharField(
        max_length=10, choices=AmountUnit.choices, null=True, blank=True,
    )

    # КБЖУ на 100 г
    calories = models.PositiveIntegerField(null=True, blank=True)
    proteins = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True)
    fats = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True)
    carbohydrates = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True)

    is_active = models.BooleanField(default=True)
    is_available = models.BooleanField(default=True)
    is_recommended = models.BooleanField(default=False)
    is_coming_soon = models.BooleanField(default=False)
    has_variants = models.BooleanField(default=False)

    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['sort_order', 'name_ru']

    def __str__(self):
        return self.name_ru
