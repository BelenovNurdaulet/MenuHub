from django.db import models


class TagCode(models.TextChoices):
    """Характеристики блюда (состав/диета/температура) — не путать с MarketingLabelCode:
    маркетинговые ярлыки ("Хит", "Новинка" и т.п.) выделены в отдельную модель
    MarketingLabel, т.к. у них другое назначение, логика использования и, потенциально,
    отображение в интерфейсе."""

    SPICY = 'spicy'
    HALAL = 'halal'
    VEGETARIAN = 'vegetarian'
    VEGAN = 'vegan'
    GLUTEN_FREE = 'gluten_free'
    LACTOSE_FREE = 'lactose_free'

    COLD = 'cold'
    HOT = 'hot'
    ALCOHOLIC = 'alcoholic'
    NON_ALCOHOLIC = 'non_alcoholic'

    KIDS = 'kids'
    SUGAR_FREE = 'sugar_free'


class Tag(models.Model):
    slug = models.CharField(
        max_length=50,
        choices=TagCode.choices,
        unique=True,
    )

    class Meta:
        ordering = ['slug']

    def __str__(self):
        return self.slug
