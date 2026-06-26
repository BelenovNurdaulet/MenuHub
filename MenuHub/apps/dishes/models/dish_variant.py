from django.db import models
from .dish import Dish

class DishVariant(models.Model):
    dish = models.ForeignKey(
        Dish,
        on_delete=models.CASCADE,
        related_name='variants'
    )

    name = models.CharField(max_length=100)

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    calories = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    proteins = models.DecimalField(
        max_digits=6,
        decimal_places=1,
        null=True,
        blank=True
    )

    fats = models.DecimalField(
        max_digits=6,
        decimal_places=1,
        null=True,
        blank=True
    )

    carbohydrates = models.DecimalField(
        max_digits=6,
        decimal_places=1,
        null=True,
        blank=True
    )

    weight = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    is_available = models.BooleanField(
        default=True
    )

    sort_order = models.PositiveIntegerField(
        default=0
    )

    def __str__(self):
        return f'{self.dish.name} - {self.name}'