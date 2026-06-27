from django.db import models

from MenuHub.core.models import TimeStampedModel
from .dish import Dish
from .dish_tag import Tag


class DishVariant(TimeStampedModel):
    dish = models.ForeignKey(
        Dish,
        on_delete=models.CASCADE,
        related_name='variants',
    )

    name_ru = models.CharField(max_length=100)
    name_kz = models.CharField(max_length=100, blank=True)
    name_en = models.CharField(max_length=100, blank=True)

    price = models.DecimalField(max_digits=10, decimal_places=2)

    calories = models.PositiveIntegerField(null=True, blank=True)
    proteins = models.DecimalField(max_digits=6, decimal_places=1, null=True, blank=True)
    fats = models.DecimalField(max_digits=6, decimal_places=1, null=True, blank=True)
    carbohydrates = models.DecimalField(max_digits=6, decimal_places=1, null=True, blank=True)
    weight = models.PositiveIntegerField(null=True, blank=True)

    tags = models.ManyToManyField(
        Tag,
        related_name='dish_variants',
        blank=True,
    )

    is_available = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['sort_order']

    def __str__(self):
        return f'{self.dish.name_ru} — {self.name_ru}'
