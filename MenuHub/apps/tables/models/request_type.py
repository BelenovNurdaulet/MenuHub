from django.db import models


class TableRequestType(models.Model):
    code = models.CharField(max_length=50, unique=True)

    name_ru = models.CharField(max_length=100)
    name_kz = models.CharField(max_length=100, blank=True)
    name_en = models.CharField(max_length=100, blank=True)

    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name_ru
