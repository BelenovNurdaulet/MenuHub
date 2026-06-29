import secrets
import string

from django.db import IntegrityError, models, transaction

from MenuHub.core.models import TimeStampedModel


def generate_token():
    alphabet = string.ascii_uppercase + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(8))


class Table(TimeStampedModel):
    restaurant = models.ForeignKey(
        'restaurants.Restaurant',
        on_delete=models.CASCADE,
        related_name='tables',
    )

    number = models.PositiveIntegerField()
    token = models.CharField(max_length=8, unique=True, default=generate_token)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = [('restaurant', 'number')]

    def save(self, *args, **kwargs):
        for _ in range(10):
            try:
                with transaction.atomic():
                    super().save(*args, **kwargs)
                return
            except IntegrityError as exc:
                if self.pk or 'token' not in str(exc):
                    raise
                self.token = generate_token()

    def __str__(self):
        return f'Table {self.number}'
