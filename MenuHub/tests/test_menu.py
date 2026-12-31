from datetime import date, datetime, timezone as tz
from decimal import Decimal
from unittest import mock

from django.test import override_settings

from MenuHub.apps.dishes.models import DishVariant
from MenuHub.apps.menus.models import Menu
from MenuHub.apps.promotions.models import Promotion, PromotionTarget

from .test_security import Base

# 20:30 UTC 10 марта — в Казахстане уже 01:30 11 марта.
LATE_EVENING_UTC = datetime(2026, 3, 10, 20, 30, tzinfo=tz.utc)


class PublicMenuBase(Base):
    def setUp(self):
        super().setUp()
        self.admin = self.login('admin_a')

    def public_dish(self):
        menu = self.client.get('/api/public/a/menu/').json()
        return menu['menus'][0]['categories'][0]['dishes'][0]

    def promote(self, kind, value):
        promotion = Promotion.objects.create(
            restaurant=self.a, title_ru='p', discount_type=kind, discount_value=Decimal(value),
        )
        PromotionTarget.objects.create(promotion=promotion, dish=self.a.dish)


class VariantPriceTests(PublicMenuBase):
    def setUp(self):
        super().setUp()
        self.a.dish.price = None
        self.a.dish.has_variants = True
        self.a.dish.save()
        for order, price in enumerate(('1190.00', '2500.00')):
            DishVariant.objects.create(dish=self.a.dish, name_ru=price, price=price, sort_order=order)

    def prices(self):
        return [v['effective_price'] for v in self.public_dish()['variants']]

    def test_without_promotion(self):
        self.assertEqual(self.prices(), ['1190.00', '2500.00'])

    def test_percentage_applies_to_each_variant_and_is_rounded(self):
        self.promote('percentage', '15')
        self.assertEqual(self.prices(), ['1011.50', '2125.00'])

    def test_fixed_price_never_raises_price(self):
        self.promote('fixed', '2000')
        self.assertEqual(self.prices(), ['1190.00', '2000.00'])

    def test_discount_over_hundred_percent_is_not_negative(self):
        self.promote('percentage', '500')
        self.assertEqual(self.prices(), ['0.00', '0.00'])


class TimezoneTests(PublicMenuBase):
    def test_dates_follow_restaurant_timezone(self):
        menu = Menu(is_active=True, start_date=date(2026, 3, 11), end_date=date(2026, 3, 11))
        promotion = Promotion.objects.create(
            restaurant=self.a, title_ru='p', start_date=date(2026, 3, 11), end_date=date(2026, 3, 11),
        )
        with mock.patch('django.utils.timezone.now', return_value=LATE_EVENING_UTC):
            self.assertTrue(menu.is_currently_active)
            self.assertTrue(promotion.is_currently_active)
            self.assertIn(promotion, Promotion.objects.currently_active())

    def test_profile_reports_timezone(self):
        self.assertEqual(self.client.get('/api/public/a/profile/').json()['timezone'], 'Asia/Almaty')


class WorkingHoursTests(PublicMenuBase):
    def save(self, opens, closes, break_starts=None, break_ends=None):
        item = {
            'weekday': 0, 'is_closed': False, 'opens_at': opens, 'closes_at': closes,
            'break_starts_at': break_starts, 'break_ends_at': break_ends,
        }
        return self.admin.patch(
            f'/api/{self.a.id}/settings/working-hours/', {'items': [item]}, format='json',
        ).status_code

    def test_overnight_hours(self):
        self.assertEqual(self.save('18:00', '02:00'), 200)
        self.assertEqual(self.save('12:00', '00:00'), 200)
        self.assertEqual(self.save('10:00', '10:00'), 400)

    def test_break_must_be_inside_hours(self):
        self.assertEqual(self.save('10:00', '22:00', '14:00', '15:00'), 200)
        self.assertEqual(self.save('18:00', '04:00', '23:30', '00:30'), 200)
        self.assertEqual(self.save('10:00', '22:00', '15:00', '14:00'), 400)
        self.assertEqual(self.save('10:00', '22:00', '08:00', '09:00'), 400)
        self.assertEqual(self.save('18:00', '02:00', '03:00', '04:00'), 400)


class DishScheduleTests(PublicMenuBase):
    def save(self, starts, ends):
        item = {'weekday': 4, 'mode': 'scheduled', 'starts_at': starts, 'ends_at': ends}
        return self.admin.patch(
            f'/api/{self.a.id}/dishes/{self.a.dish.id}/schedule/', {'items': [item]}, format='json',
        ).status_code

    def test_overnight_window_reaches_guests_immediately(self):
        self.assertEqual(self.public_dish()['schedule'], [])
        self.assertEqual(self.save('22:00', '02:00'), 200)
        self.assertEqual(self.public_dish()['schedule'][0]['starts_at'], '22:00:00')
        self.assertEqual(self.save('22:00', '22:00'), 400)


class PublicReadThrottleTests(PublicMenuBase):
    def codes(self, **headers):
        return {self.client.get('/api/public/a/profile/', **headers).status_code for _ in range(125)}

    @override_settings(SSR_INTERNAL_KEY='test-key')
    def test_only_the_right_key_skips_the_limit(self):
        self.assertEqual(self.codes(HTTP_X_INTERNAL_KEY='test-key'), {200})
        self.assertEqual(self.codes(HTTP_X_INTERNAL_KEY='wrong'), {200, 429})

    @override_settings(SSR_INTERNAL_KEY='')
    def test_empty_key_does_not_disable_the_limit(self):
        self.assertEqual(self.codes(HTTP_X_INTERNAL_KEY=''), {200, 429})
