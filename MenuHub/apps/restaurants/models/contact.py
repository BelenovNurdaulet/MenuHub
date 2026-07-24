from django.db import models

from MenuHub.core.models import BaseModel


class RestaurantContact(BaseModel):
    class ContactType(models.TextChoices):
        TELEGRAM = 'telegram', 'Telegram'
        WHATSAPP = 'whatsapp', 'WhatsApp'
        PHONE = 'phone', 'Телефон'

    restaurant = models.ForeignKey(
        'restaurants.Restaurant',
        on_delete=models.CASCADE,
        related_name='contacts',
    )

    type = models.CharField(max_length=20, choices=ContactType.choices)
    value = models.CharField(max_length=255)
    description = models.CharField(max_length=255, blank=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['sort_order', 'id']
        verbose_name = 'Restaurant Contact'

    def __str__(self):
        return f'{self.restaurant} — {self.type}: {self.value}'
