from django.db import models
from django.utils import timezone

from MenuHub.core.models import TimeStampedModel


class Promotion(TimeStampedModel):
    class DiscountType(models.TextChoices):
        PERCENTAGE = 'percentage', 'Процент'
        FIXED = 'fixed', 'Фиксированная цена'
        INFO = 'info', 'Информационная'

    restaurant = models.ForeignKey(
        'restaurants.Restaurant',
        on_delete=models.CASCADE,
        related_name='promotions',
    )

    title_ru = models.CharField(max_length=200)
    title_kz = models.CharField(max_length=200, blank=True)
    title_en = models.CharField(max_length=200, blank=True)

    description_ru = models.TextField(blank=True)
    description_kz = models.TextField(blank=True)
    description_en = models.TextField(blank=True)

    image = models.ImageField(upload_to='promotions/', blank=True, null=True)

    discount_type = models.CharField(
        max_length=20,
        choices=DiscountType.choices,
        default=DiscountType.INFO,
    )
    discount_value = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
    )

    dishes = models.ManyToManyField(
        'dishes.Dish',
        blank=True,
        related_name='promotions',
    )
    categories = models.ManyToManyField(
        'categories.Category',
        blank=True,
        related_name='promotions',
    )

    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-start_date', 'title_ru']

    def __str__(self):
        return self.title_ru

    @property
    def is_currently_active(self) -> bool:
        if not self.is_active:
            return False
        today = timezone.now().date()
        if self.start_date and today < self.start_date:
            return False
        if self.end_date and today > self.end_date:
            return False
        return True
