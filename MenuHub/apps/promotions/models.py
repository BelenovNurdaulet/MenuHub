from django.db import models
from django.utils import timezone

from MenuHub.core.models import BaseModel


class PromotionQuerySet(models.QuerySet):
    def currently_active(self):
        today = timezone.now().date()
        return self.filter(is_active=True).filter(
            models.Q(start_date__isnull=True) | models.Q(start_date__lte=today)
        ).filter(
            models.Q(end_date__isnull=True) | models.Q(end_date__gte=today)
        )


class Promotion(BaseModel):
    class DiscountType(models.TextChoices):
        PERCENTAGE = 'percentage', 'Процент'
        FIXED = 'fixed', 'Фиксированная цена'
        INFO = 'info', 'Информационная'

    restaurant = models.ForeignKey(
        'restaurants.Restaurant',
        on_delete=models.CASCADE,
        related_name='promotions',
    )

    title_ru = models.CharField(max_length=200)
    title_kz = models.CharField(max_length=200, blank=True)
    title_en = models.CharField(max_length=200, blank=True)

    description_ru = models.TextField(blank=True)
    description_kz = models.TextField(blank=True)
    description_en = models.TextField(blank=True)

    image = models.ImageField(upload_to='promotions/', blank=True, null=True)

    discount_type = models.CharField(
        max_length=20,
        choices=DiscountType.choices,
        default=DiscountType.INFO,
    )
    discount_value = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
    )

    # Используется только как tie-break между двумя одновременно активными акциями
    # одинаковой специфичности таргета (обе через категорию, либо обе напрямую на
    # блюдо) — при разной специфичности всегда побеждает более прямой таргет,
    # см. promotions.services.resolve_dish_promotion.
    priority = models.IntegerField(default=0)

    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    objects = PromotionQuerySet.as_manager()

    class Meta:
        ordering = ['-start_date', 'title_ru']

    def __str__(self):
        return self.title_ru

    @property
    def is_currently_active(self) -> bool:
        if not self.is_active:
            return False
        today = timezone.now().date()
        if self.start_date and today < self.start_date:
            return False
        if self.end_date and today > self.end_date:
            return False
        return True


class PromotionTarget(BaseModel):
    """
    Нормализованный таргетинг акции: одна строка = один таргет (блюдо ИЛИ
    категория, никогда оба и никогда ни одного — обеспечено CheckConstraint).
    Заменяет прежние независимые Promotion.dishes/Promotion.categories M2M,
    которые допускали произвольную комбинацию без валидации.
    """

    promotion = models.ForeignKey(
        Promotion,
        on_delete=models.CASCADE,
        related_name='targets',
    )
    dish = models.ForeignKey(
        'dishes.Dish',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='promotion_targets',
    )
    category = models.ForeignKey(
        'categories.Category',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='promotion_targets',
    )

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(dish__isnull=False, category__isnull=True)
                    | models.Q(dish__isnull=True, category__isnull=False)
                ),
                name='promotiontarget_exactly_one_of_dish_or_category',
            ),
            models.UniqueConstraint(
                fields=['promotion', 'dish'],
                condition=models.Q(dish__isnull=False),
                name='promotiontarget_unique_promotion_dish',
            ),
            models.UniqueConstraint(
                fields=['promotion', 'category'],
                condition=models.Q(category__isnull=False),
                name='promotiontarget_unique_promotion_category',
            ),
        ]

    def __str__(self):
        target = f'dish:{self.dish_id}' if self.dish_id else f'category:{self.category_id}'
        return f'{self.promotion_id} -> {target}'
