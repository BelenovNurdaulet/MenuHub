"""Настройки для тестов: python manage.py test MenuHub --settings=MenuHub.config.settings_test"""
import os

os.environ.setdefault('DJANGO_SECRET_KEY', 'test-only-key-0123456789-0123456789-0123456789')

from .settings import *  # noqa: E402,F401,F403

# Миграции не хранятся в репозитории — таблицы создаются напрямую из моделей.
# Сторонние приложения тоже здесь: их миграции ссылаются на нашу модель пользователя.
MIGRATION_MODULES = {
    app: None
    for app in (
        'admin', 'auth', 'contenttypes', 'sessions', 'token_blacklist',
        'restaurants', 'users', 'categories', 'dishes', 'menus', 'promotions', 'tables',
    )
}
CACHES = {'default': {'BACKEND': 'django.core.cache.backends.locmem.LocMemCache'}}
PASSWORD_HASHERS = ['django.contrib.auth.hashers.MD5PasswordHasher']
