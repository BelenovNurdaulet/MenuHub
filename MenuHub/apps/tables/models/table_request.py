from django.db import models

from MenuHub.apps.tables.models.table import Table
from MenuHub.apps.tables.models.table_request_type import TableRequestType


class TableRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Ожидает'
        COMPLETED = 'completed', 'Завершен'
        CANCELLED = 'cancelled', 'Отменен'

    table = models.ForeignKey(
        Table,
        on_delete=models.CASCADE,
        related_name='requests'
    )


    request_type = models.ForeignKey(
        TableRequestType,
        on_delete=models.PROTECT,
        related_name='requests'
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )

    comment = models.TextField(
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f'{self.table} - {self.request_type.name}'