from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from MenuHub.core.models import BaseModel


class TableGroup(BaseModel):
    restaurant = models.ForeignKey(
        'restaurants.Restaurant',
        on_delete=models.CASCADE,
        related_name='table_groups',
    )

    name = models.CharField(max_length=100)
    use_restaurant_fee = models.BooleanField(default=True)
    service_charge_percent = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )

    class Meta:
        unique_together = [('restaurant', 'name')]
        ordering = ['name']

    def __str__(self):
        return self.name
