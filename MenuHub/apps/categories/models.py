from django.db import models
from MenuHub.apps.menus.models import Menu


class Category(models.Model):
    name = models.CharField(
        max_length=100,
        unique=True
    )

    is_active = models.BooleanField(default=True)

    menu = models.ForeignKey(
        Menu,
        on_delete=models.CASCADE,
        related_name='categories'
    )

    def __str__(self):
        return self.name