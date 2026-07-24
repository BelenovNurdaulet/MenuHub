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

python manage.py shell -c "
from MenuHub.apps.dishes.models import MarketingLabel, MarketingLabelCode, Tag, TagCode
for code in TagCode.values:
    Tag.objects.get_or_create(slug=code)
for code in MarketingLabelCode.values:
    MarketingLabel.objects.get_or_create(slug=code)
print('Tags/marketing labels seeded')
"

exec gunicorn MenuHub.config.wsgi:application \
    --bind 0.0.0.0:8000 \
    --workers "${GUNICORN_WORKERS:-3}" \
    --access-logfile - \
    --error-logfile -
