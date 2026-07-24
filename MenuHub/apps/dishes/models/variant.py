from django.db import models

from MenuHub.core.models import BaseModel
from .choices import AmountUnit, PriceUnit
from .dish import Dish


class DishVariant(BaseModel):
    dish = models.ForeignKey(Dish, on_delete=models.CASCADE, related_name='variants')

    name_ru = models.CharField(max_length=100)
    name_kz = models.CharField(max_length=100, blank=True)
    name_en = models.CharField(max_length=100, blank=True)

    price = models.DecimalField(max_digits=10, decimal_places=2)
    price_unit = models.CharField(
        max_length=20, choices=PriceUnit.choices, null=True, blank=True,
    )

    amount_value = models.DecimalField(max_digits=7, decimal_places=2, null=True, blank=True)
    amount_unit = models.CharField(
        max_length=10, choices=AmountUnit.choices, null=True, blank=True,
    )

    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['sort_order', 'name_ru']

    def __str__(self):
        return f'{self.dish.name_ru} — {self.name_ru}'
