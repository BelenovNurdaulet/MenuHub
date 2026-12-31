"""
Кеш публичных данных ресторана (профиль + агрегированный payload меню) — см.
архитектурное обсуждение (Nginx -> Redis -> Django -> Postgres). Postgres остаётся
источником истины; Redis — чистый, безболезненно теряемый кеш перед ним (см.
docker-compose.yml: redis запущен с --save "", персистентность не нужна).

Инвалидация — явная (вызовы refresh_restaurant_public_cache из сервис-/view-слоя при
сохранении ресторана/меню/категории/блюда/варианта/акции/настроек), TTL — только
защитная подстраховка на случай пропущенного вызова, а не основной механизм.
"""
from __future__ import annotations

from django.core.cache import cache

_VERSION = 'v2'

# Подстраховка на случай пропущенной явной инвалидации — не основной механизм.
DEFAULT_TIMEOUT = 60 * 10


def profile_cache_key(restaurant_id: int) -> str:
    return f'public:{_VERSION}:restaurant:{restaurant_id}:profile'


def menu_cache_key(restaurant_id: int) -> str:
    return f'public:{_VERSION}:restaurant:{restaurant_id}:menu'


def get_cached_profile(restaurant_id: int):
    return cache.get(profile_cache_key(restaurant_id))


def get_cached_menu(restaurant_id: int):
    return cache.get(menu_cache_key(restaurant_id))


def clear_restaurant_public_cache(restaurant_id: int) -> None:
    cache.delete_many([profile_cache_key(restaurant_id), menu_cache_key(restaurant_id)])


def refresh_restaurant_public_cache(restaurant) -> None:
    """
    Единственная точка входа для инвалидации, вызывается из write-пути (view/сервис-
    слой) при любом изменении ресторана/меню/категории/блюда/варианта/акции/настроек.

    Пересчитывает и сразу перезаписывает оба ключа (а не просто удаляет их) — это
    убирает окно cache stampede: без синхронного прогрева несколько параллельных
    посетителей популярного ресторана в обеденный пик могли бы одновременно
    промахнуться мимо кеша сразу после сохранения в админке и одновременно ударить
    в Postgres той же тяжёлой выборкой.

    Намеренное упрощение: перезаписывает profile и menu вместе, даже если конкретное
    изменение затронуло только один из payload'ов (например, правка контакта влияет
    только на профиль) — при текущем масштабе (десятки-сотни ресторанов) лишний
    пересчёт второго payload'а дешевле, чем поддержка тонкой per-payload инвалидации.

    Ожидает `restaurant` со свежим `is_active` (не удалённый инстанс) — для удаления
    самого ресторана используйте clear_restaurant_public_cache(id) напрямую.
    """
    if not restaurant.is_active:
        clear_restaurant_public_cache(restaurant.id)
        return

    # Отложенный импорт: core/ — низкоуровневый общий пакет, apps.public зависит от
    # доменных приложений (restaurants/menus/dishes/promotions) — импорт на верхнем
    # уровне модуля создал бы тяжёлую загрузку при импорте core.cache.public оттуда,
    # где сейчас используется (core/http/mixins.py, до готовности реестра приложений).
    from MenuHub.apps.public.serializers import build_menu_payload, build_profile_payload

    cache.set(profile_cache_key(restaurant.id), build_profile_payload(restaurant), DEFAULT_TIMEOUT)
    cache.set(menu_cache_key(restaurant.id), build_menu_payload(restaurant), DEFAULT_TIMEOUT)
