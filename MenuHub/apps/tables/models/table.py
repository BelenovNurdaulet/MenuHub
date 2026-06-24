import secrets
import string

from django.db import models


def generate_token():
    alphabet = string.ascii_uppercase + string.digits

    while True:
        token = ''.join(
            secrets.choice(alphabet)
            for _ in range(8)
        )

        if not Table.objects.filter(token=token).exists():
            return token


class Table(models.Model):
    number = models.PositiveIntegerField(
        unique=True
    )

    token = models.CharField(
        max_length=8,
        unique=True,
        default=generate_token
    )

    is_active = models.BooleanField(
        default=True
    )

    def __str__(self):
        return f'Стол {self.number}'