from django.db import models


class Settings(models.Model):
    is_russian_enabled = models.BooleanField(default=True)
    is_kazakh_enabled = models.BooleanField(default=True)
    is_english_enabled = models.BooleanField(default=False)

    service_charge_percent = models.DecimalField(...)

    class Meta:
        verbose_name = 'Settings'
