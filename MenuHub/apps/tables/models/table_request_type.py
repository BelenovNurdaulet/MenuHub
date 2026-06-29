from django.db import models

from MenuHub.core.models import BaseModel


class TableRequestType(BaseModel):
    restaurant = models.ForeignKey(
        'restaurants.Restaurant',
        on_delete=models.CASCADE,
        related_name='request_types',
    )

    code = models.CharField(max_length=50)

    name_ru = models.CharField(max_length=100)
    name_kz = models.CharField(max_length=100, blank=True)
    name_en = models.CharField(max_length=100, blank=True)

    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = [('restaurant', 'code')]

    def __str__(self):
        return self.name_ru
