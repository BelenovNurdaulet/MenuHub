from django.db import models

from MenuHub.core.models import BaseModel


class RestaurantWorkingHours(BaseModel):
    class Weekday(models.IntegerChoices):
        MONDAY = 0, 'Понедельник'
        TUESDAY = 1, 'Вторник'
        WEDNESDAY = 2, 'Среда'
        THURSDAY = 3, 'Четверг'
        FRIDAY = 4, 'Пятница'
        SATURDAY = 5, 'Суббота'
        SUNDAY = 6, 'Воскресенье'

    restaurant = models.ForeignKey(
        'restaurants.Restaurant',
        on_delete=models.CASCADE,
        related_name='working_hours',
    )

    weekday = models.PositiveSmallIntegerField(choices=Weekday.choices)

    is_closed = models.BooleanField(default=False)
    opens_at = models.TimeField(null=True, blank=True)
    closes_at = models.TimeField(null=True, blank=True)
    break_starts_at = models.TimeField(null=True, blank=True)
    break_ends_at = models.TimeField(null=True, blank=True)

    class Meta:
        unique_together = [('restaurant', 'weekday')]
        ordering = ['weekday']
        verbose_name = 'Restaurant Working Hours'
        verbose_name_plural = 'Restaurant Working Hours'

    def __str__(self):
        return f'{self.restaurant} — {self.get_weekday_display()}'
