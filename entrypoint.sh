#!/bin/sh
set -e

python manage.py makemigrations --noinput
python manage.py migrate --noinput
python manage.py collectstatic --noinput

python manage.py shell -c "
from MenuHub.apps.users.models import User
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser(username='admin', password='123456')
    print('Admin created')
"

exec gunicorn MenuHub.config.wsgi:application \
    --bind 0.0.0.0:8000 \
    --workers "${GUNICORN_WORKERS:-3}" \
    --access-logfile - \
    --error-logfile -
