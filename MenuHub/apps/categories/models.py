from django.db import models

from MenuHub.apps.menus.models import Menu
from MenuHub.core.models import TimeStampedModel


class Category(TimeStampedModel):
    name_ru = models.CharField(max_length=100)
    name_kz = models.CharField(max_length=100, blank=True)
    name_en = models.CharField(max_length=100, blank=True)

    is_active = models.BooleanField(default=True)

    menu = models.ForeignKey(
        Menu,
        on_delete=models.CASCADE,
        related_name='categories',
    )

    class Meta:
        unique_together = [('menu', 'name_ru')]

    def __str__(self):
        return self.name_ru
