"""
Разрешение конфликтов между одновременно активными акциями.

Правило (см. архитектурный анализ): если одно блюдо покрыто несколькими
активными акциями — напрямую (Promotion.targets содержит его) и/или через одну
из его категорий — побеждает:
  1) более специфичный таргет: прямое назначение на блюдо важнее назначения
     через категорию;
  2) при равной специфичности — более высокий Promotion.priority;
  3) при равенстве и того, и другого — более крупная discount_value.
Раньше эта логика вообще не существовала: скидка нигде не считалась.
"""
from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal
from typing import Iterable, Optional

from django.db.models import Q

from .models import Promotion, PromotionTarget


def _sort_key(promotion: Promotion, is_direct: bool) -> tuple:
    return (1 if is_direct else 0, promotion.priority, promotion.discount_value or Decimal('0'))


def get_active_promotions_for_dish(dish) -> list[Promotion]:
    """Все акции, активные прямо сейчас и покрывающие блюдо напрямую или через категорию."""
    category_ids = [c.id for c in dish.categories.all()]
    targets = PromotionTarget.objects.filter(
        Q(dish_id=dish.id) | Q(category_id__in=category_ids)
    ).select_related('promotion')
    promotions_by_id = {t.promotion_id: t.promotion for t in targets}
    return [p for p in promotions_by_id.values() if p.is_currently_active]


def resolve_dish_promotion(dish) -> Optional[Promotion]:
    """Возвращает акцию-победителя для блюда, либо None, если активных акций нет."""
    category_ids = {c.id for c in dish.categories.all()}
    targets = PromotionTarget.objects.filter(
        Q(dish_id=dish.id) | Q(category_id__in=category_ids)
    ).select_related('promotion')

    best_promotion: Optional[Promotion] = None
    best_key: Optional[tuple] = None
    seen_promotion_ids: set[int] = set()

    for target in targets:
        promotion = target.promotion
        if promotion.id in seen_promotion_ids:
            continue
        if not promotion.is_currently_active:
            continue
        seen_promotion_ids.add(promotion.id)
        is_direct = target.dish_id == dish.id
        key = _sort_key(promotion, is_direct)
        if best_key is None or key > best_key:
            best_key = key
            best_promotion = promotion

    return best_promotion


def resolve_promotions_for_dishes(dishes: Iterable) -> dict[int, Optional[Promotion]]:
    """
    Версия resolve_dish_promotion без N+1 для списков — один запрос на все
    таргеты вместо запроса на каждое блюдо. Ожидает, что `dishes` уже
    prefetch_related('categories') (как в DishViewSet.get_queryset).
    """
    dishes = list(dishes)
    if not dishes:
        return {}

    category_ids_by_dish: dict[int, set[int]] = {
        dish.id: {c.id for c in dish.categories.all()} for dish in dishes
    }
    dish_ids = list(category_ids_by_dish.keys())
    all_category_ids = set().union(*category_ids_by_dish.values()) if category_ids_by_dish else set()

    targets = PromotionTarget.objects.filter(
        Q(dish_id__in=dish_ids) | Q(category_id__in=all_category_ids)
    ).select_related('promotion')

    best_by_dish: dict[int, Optional[Promotion]] = {dish_id: None for dish_id in dish_ids}
    best_key_by_dish: dict[int, tuple] = {}

    def consider(dish_id: int, promotion: Promotion, is_direct: bool) -> None:
        if not promotion.is_currently_active:
            return
        key = _sort_key(promotion, is_direct)
        if dish_id not in best_key_by_dish or key > best_key_by_dish[dish_id]:
            best_key_by_dish[dish_id] = key
            best_by_dish[dish_id] = promotion

    for target in targets:
        if target.dish_id is not None:
            if target.dish_id in best_by_dish:
                consider(target.dish_id, target.promotion, is_direct=True)
        elif target.category_id is not None:
            for dish_id, category_ids in category_ids_by_dish.items():
                if target.category_id in category_ids:
                    consider(dish_id, target.promotion, is_direct=False)

    return best_by_dish


def compute_effective_price(item, promotion: Optional[Promotion]) -> Decimal | None:
    """Цена блюда или его варианта с учётом акции. Акция никогда не повышает цену."""
    price = item.price
    if promotion is None or price is None or not promotion.discount_value:
        return price
    if promotion.discount_type == Promotion.DiscountType.PERCENTAGE:
        discounted = price * (Decimal('100') - promotion.discount_value) / Decimal('100')
    elif promotion.discount_type == Promotion.DiscountType.FIXED:
        discounted = promotion.discount_value
    else:
        return price
    discounted = discounted.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    return min(price, max(discounted, Decimal('0.00')))
