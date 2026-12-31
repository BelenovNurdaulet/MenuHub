import os
import subprocess
import sys
from io import StringIO
from unittest import mock

from django.core.cache import cache
from django.core.management import CommandError, call_command
from django.test import TestCase
from rest_framework.test import APIClient

from MenuHub.apps.authentication import services
from MenuHub.apps.categories.models import Category
from MenuHub.apps.dishes.models import Dish, DishVariant
from MenuHub.apps.menus.models import Menu
from MenuHub.apps.restaurants.models import Restaurant, RestaurantSettings
from MenuHub.apps.tables.models import Table, TableGroup, TableRequest, TableRequestType
from MenuHub.apps.users.models import User

PASSWORD = 'initial-pass-1'


class Base(TestCase):
    def setUp(self):
        cache.clear()
        self.a, self.b = self._restaurant('a'), self._restaurant('b')
        self.superadmin = User.objects.create_superuser('root', PASSWORD)

    def _restaurant(self, slug):
        r = Restaurant.objects.create(name=slug, slug=slug)
        RestaurantSettings.objects.create(restaurant=r, wifi_name='net', wifi_password='wifi-' + slug)
        for role in ('admin', 'waiter'):
            User.objects.create_user(f'{role}_{slug}', PASSWORD, role=role, restaurant=r)
        category = Category.objects.create(name_ru='c', menu=Menu.objects.create(restaurant=r, name_ru='m'))
        r.dish = Dish.objects.create(restaurant=r, name_ru='d', price=100)
        r.dish.categories.add(category)
        r.group = TableGroup.objects.create(restaurant=r, name='g')
        r.table = Table.objects.create(restaurant=r, group=r.group, number=1)
        r.request = TableRequest.objects.create(
            table=r.table,
            request_type=TableRequestType.objects.create(restaurant=r, code='waiter', name_ru='w'),
        )
        return r

    def login(self, username, password=PASSWORD):
        client = APIClient()
        response = client.post('/api/auth/login/', {'username': username, 'password': password}, format='json')
        self.assertEqual(response.status_code, 200)
        client.credentials(HTTP_X_CSRFTOKEN=client.cookies['csrftoken'].value)
        cache.clear()  # вход в тестах не должен расходовать лимит попыток
        return client


class TenantIsolationTests(Base):
    def paths(self, r):
        base = f'/api/{r.id}/tables/'
        return [base, f'{base}{r.table.id}/', f'{base}groups/', f'{base}groups/{r.group.id}/', f'{base}requests/']

    def test_staff_cannot_read_other_restaurant(self):
        for username in ('waiter_a', 'admin_a'):
            client = self.login(username)
            for path in self.paths(self.b):
                self.assertEqual(client.get(path).status_code, 403, (username, path))

    def test_staff_and_superadmin_can_read(self):
        for username in ('waiter_a', 'admin_a', 'root'):
            client = self.login(username)
            for path in self.paths(self.a):
                self.assertEqual(client.get(path).status_code, 200, (username, path))

    def test_anonymous_cannot_read(self):
        for path in self.paths(self.a):
            self.assertEqual(APIClient().get(path).status_code, 401, path)

    def test_request_status_only_by_own_staff(self):
        path = f'/api/{self.b.id}/tables/requests/{self.b.request.id}/'
        response = self.login('waiter_a').patch(path, {'status': 'cancelled'}, format='json')
        self.assertEqual(response.status_code, 403)
        self.b.request.refresh_from_db()
        self.assertEqual(self.b.request.status, 'pending')
        self.assertEqual(self.login('waiter_b').patch(path, {'status': 'completed'}, format='json').status_code, 200)

    def test_guest_can_still_call_waiter(self):
        response = APIClient().post(
            f'/api/{self.a.id}/tables/requests/', {'token': self.a.table.token, 'type_code': 'waiter'}, format='json',
        )
        self.assertEqual(response.status_code, 201)

    def test_variant_only_for_own_dish(self):
        client, path = self.login('admin_b'), f'/api/{self.b.id}/dishes/variants/'
        body = {'name_ru': 'v', 'price': '1.00'}
        self.assertEqual(client.post(path, {**body, 'dish': self.a.dish.id}, format='json').status_code, 400)
        self.assertFalse(DishVariant.objects.filter(dish=self.a.dish).exists())
        self.assertEqual(client.post(path, {**body, 'dish': self.b.dish.id}, format='json').status_code, 201)


class WifiTests(Base):
    def test_wifi_visible_only_to_own_staff(self):
        path = f'/api/{self.a.id}/settings/'
        for client in (APIClient(), self.login('waiter_b'), self.login('admin_b')):
            response = client.get(path)
            self.assertEqual(response.status_code, 200)
            self.assertNotIn('wifi_name', response.data)
            self.assertNotIn('wifi_password', response.data)
        for username in ('waiter_a', 'admin_a', 'root'):
            self.assertEqual(self.login(username).get(path).data['wifi_password'], 'wifi-a')

    def test_admin_gets_wifi_after_update(self):
        response = self.login('admin_a').patch(f'/api/{self.a.id}/settings/', {'wifi_password': 'new'}, format='json')
        self.assertEqual(response.data['wifi_password'], 'new')


class LoginThrottleTests(Base):
    def attempt(self, forwarded_for):
        return APIClient().post(
            '/api/auth/login/', {'username': 'root', 'password': 'bad'}, format='json',
            HTTP_X_FORWARDED_FOR=forwarded_for,
        ).status_code

    def test_spoofed_header_does_not_bypass_limit(self):
        # nginx дописывает реальный адрес последним, всё левее прислал клиент.
        codes = [self.attempt(f'1.2.3.{i}, 203.0.113.7') for i in range(12)]
        self.assertEqual(codes, [401] * 10 + [429] * 2)
        self.assertEqual(self.attempt('203.0.113.8'), 401)


class TokenTests(Base):
    def refresh(self, token):
        client = APIClient()
        client.cookies['refresh_token'] = token
        return client.post('/api/auth/refresh/')

    def test_refresh_token_is_single_use(self):
        old = self.login('admin_a').cookies['refresh_token'].value
        response = self.refresh(old)
        self.assertEqual(response.status_code, 200)
        new = response.cookies['refresh_token'].value
        self.assertNotEqual(old, new)
        self.assertEqual(self.refresh(old).status_code, 200)  # параллельная вкладка
        cache.clear()  # запас времени истёк
        self.assertEqual(self.refresh(old).status_code, 401)
        self.assertEqual(self.refresh(new).status_code, 200)

    def test_grace_period_is_short(self):
        self.assertLessEqual(services.ROTATION_GRACE_SECONDS, 60)

    def test_logout_revokes_refresh_immediately(self):
        client = self.login('admin_a')
        token = client.cookies['refresh_token'].value
        self.assertEqual(client.post('/api/auth/logout/').status_code, 204)
        self.assertEqual(self.refresh(token).status_code, 401)

    def test_password_change_revokes_sessions(self):
        victim = self.login('admin_a')
        token = victim.cookies['refresh_token'].value
        user = User.objects.get(username='admin_a')
        response = self.login('root').post(
            f'/api/{self.a.id}/users/{user.id}/set-password/', {'password': 'changed-pass-2'}, format='json',
        )
        self.assertEqual(response.status_code, 204)
        self.assertEqual(victim.get('/api/auth/me/').status_code, 401)
        self.assertEqual(self.refresh(token).status_code, 401)
        # Со старой cookie в браузере можно войти заново.
        response = victim.post(
            '/api/auth/login/', {'username': 'admin_a', 'password': 'changed-pass-2'}, format='json',
        )
        self.assertEqual(response.status_code, 200)

    def test_own_password_change_keeps_current_session(self):
        client, other = self.login('admin_a'), self.login('admin_a')
        user = User.objects.get(username='admin_a')
        client.post(f'/api/{self.a.id}/users/{user.id}/set-password/', {'password': 'changed-pass-2'}, format='json')
        self.assertEqual(client.get('/api/auth/me/').status_code, 200)
        self.assertEqual(other.get('/api/auth/me/').status_code, 401)

    def test_disabled_user_cannot_refresh(self):
        token = self.login('admin_a').cookies['refresh_token'].value
        User.objects.filter(username='admin_a').update(is_active=False)
        self.assertEqual(self.refresh(token).status_code, 401)

    def test_garbage_token(self):
        self.assertEqual(self.refresh('garbage').status_code, 401)


class DefaultsTests(TestCase):
    def load_settings(self, **env):
        clean = {k: v for k, v in os.environ.items() if not k.startswith('DJANGO_')}
        return subprocess.run(
            [sys.executable, '-c', 'from MenuHub.config import settings; print(settings.DEBUG)'],
            env={**clean, **env}, capture_output=True, text=True,
        )

    def test_secret_key_is_required(self):
        for env in ({}, {'DJANGO_SECRET_KEY': 'your-secret-key-here'}, {'DJANGO_SECRET_KEY': 'django-insecure-x'}):
            self.assertIn('ImproperlyConfigured', self.load_settings(**env).stderr)

    def test_debug_is_off_by_default(self):
        self.assertEqual(self.load_settings(DJANGO_SECRET_KEY='k' * 50).stdout.strip(), 'False')

    def run_command(self, **env):
        out = StringIO()
        with mock.patch.dict(os.environ, {'ADMIN_USERNAME': '', 'ADMIN_PASSWORD': '', **env}):
            call_command('ensure_admin', stdout=out, stderr=out)
        return out.getvalue()

    def test_no_admin_without_password(self):
        self.assertIn('не создан', self.run_command())
        self.assertFalse(User.objects.exists())

    def test_weak_password_rejected(self):
        with self.assertRaises(CommandError):
            self.run_command(ADMIN_PASSWORD='123456')

    def test_admin_created_once(self):
        self.run_command(ADMIN_PASSWORD='long-Unusual-pass-9')
        self.run_command(ADMIN_PASSWORD='another-Unusual-pass-9')
        self.assertTrue(User.objects.get().check_password('long-Unusual-pass-9'))

    def test_warns_about_leaked_password(self):
        User.objects.create_superuser('admin', '123456')
        self.assertIn('стандартный пароль', self.run_command())
