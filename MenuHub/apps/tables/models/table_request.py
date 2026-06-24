from django.db import models

from .table import Table
from .table_request_type import TableRequestType


class TableRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending'
        COMPLETED = 'completed'
        CANCELLED = 'cancelled'

    table = models.ForeignKey(Table, on_delete=models.CASCADE, related_name='requests')
    request_type = models.ForeignKey(TableRequestType, on_delete=models.PROTECT, related_name='requests')
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        db_index=True,
    )
    comment = models.CharField(max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.table} — {self.request_type.code}'
