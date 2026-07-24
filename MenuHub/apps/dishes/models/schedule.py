from django.db import models

from MenuHub.core.models import BaseModel
from .dish import Dish


class DishSchedule(BaseModel):
    class Weekday(models.IntegerChoices):
        MONDAY = 0, 'Понедельник'
        TUESDAY = 1, 'Вторник'
        WEDNESDAY = 2, 'Среда'
        THURSDAY = 3, 'Четверг'
        FRIDAY = 4, 'Пятница'
        SATURDAY = 5, 'Суббота'
        SUNDAY = 6, 'Воскресенье'

    class Mode(models.TextChoices):
        ALL_DAY = 'all_day', 'Доступно весь день'
        SCHEDULED = 'scheduled', 'Доступно по расписанию'
        UNAVAILABLE = 'unavailable', 'Недоступно'

    dish = models.ForeignKey(Dish, on_delete=models.CASCADE, related_name='schedule')
    weekday = models.PositiveSmallIntegerField(choices=Weekday.choices)
    mode = models.CharField(max_length=20, choices=Mode.choices, default=Mode.ALL_DAY)
    starts_at = models.TimeField(null=True, blank=True)
    ends_at = models.TimeField(null=True, blank=True)

    class Meta:
        unique_together = [('dish', 'weekday')]
        ordering = ['weekday']
        verbose_name = 'Dish Schedule'
        verbose_name_plural = 'Dish Schedule'

    def __str__(self):
        return f'{self.dish} — {self.get_weekday_display()}'
