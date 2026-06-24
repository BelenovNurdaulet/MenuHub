#!/bin/sh
set -e

python manage.py makemigrations --noinput
python manage.py migrate --noinput
python manage.py compilemessages

python manage.py shell -c "
from MenuHub.apps.users.models import User
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser(username='admin', password='123456', role='admin')
    print('Admin created')
"

exec python manage.py runserver 0.0.0.0:8000
