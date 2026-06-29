import uuid

from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models

from MenuHub.core.models import BaseModel


class UserManager(BaseUserManager):
    def create_user(self, username, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', False)
        extra_fields.setdefault('is_superuser', False)
        user = self.model(username=username, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, username, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', 'superadmin')
        return self.create_user(username, password, **extra_fields)


class User(BaseModel, AbstractUser):
    # Явно переопределяем id, чтобы перебить AutoField из AbstractUser
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    class Role(models.TextChoices):
        SUPERADMIN = 'superadmin', 'SuperAdmin'
        ADMIN = 'admin', 'Admin'
        WAITER = 'waiter', 'Waiter'

    email = None
    first_name = models.CharField(max_length=150, blank=True)
    last_name = models.CharField(max_length=150, blank=True)

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.WAITER,
    )

    restaurant = models.ForeignKey(
        'restaurants.Restaurant',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='users',
    )

    objects = UserManager()

    def __str__(self):
        return self.username
