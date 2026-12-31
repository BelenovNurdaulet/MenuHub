import os

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError

from MenuHub.apps.users.models import User

# Пароль, с которым администратор создавался раньше; он опубликован в репозитории.
LEAKED_PASSWORD = '123456'


class Command(BaseCommand):
    help = 'Создаёт первого суперадмина из ADMIN_USERNAME / ADMIN_PASSWORD, если суперадминов ещё нет.'

    def handle(self, *args, **options):
        superadmins = User.objects.filter(role=User.Role.SUPERADMIN)
        if superadmins.exists():
            for user in superadmins:
                if user.check_password(LEAKED_PASSWORD):
                    self.stderr.write(self.style.WARNING(
                        f'ВНИМАНИЕ: у суперадмина "{user.username}" стандартный пароль. Смените его.'
                    ))
            return

        username = os.environ.get('ADMIN_USERNAME') or 'admin'
        password = os.environ.get('ADMIN_PASSWORD', '')
        if not password:
            self.stderr.write(self.style.WARNING(
                'Суперадмин не создан: задайте ADMIN_PASSWORD в .env и перезапустите контейнер.'
            ))
            return
        try:
            validate_password(password)
        except ValidationError as e:
            raise CommandError('ADMIN_PASSWORD слишком слабый: ' + ' '.join(e.messages))
        User.objects.create_superuser(username=username, password=password)
        self.stdout.write(f'Суперадмин "{username}" создан.')
