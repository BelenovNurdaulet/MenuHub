from django.db import models

from MenuHub.apps.menus.models import Menu
from MenuHub.core.models import BaseModel


class Category(BaseModel):
    name_ru = models.CharField(max_length=100)
    name_kz = models.CharField(max_length=100, blank=True)
    name_en = models.CharField(max_length=100, blank=True)

    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    menu = models.ForeignKey(
        Menu,
        on_delete=models.CASCADE,
        related_name='categories',
    )

    class Meta:
        unique_together = [('menu', 'name_ru')]
        ordering = ['menu', 'sort_order', 'name_ru']

    def __str__(self):
        return self.name_ru
