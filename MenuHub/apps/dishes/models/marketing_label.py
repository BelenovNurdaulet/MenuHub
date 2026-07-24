from django.db import models


class MarketingLabelCode(models.TextChoices):
    """Маркетинговые ярлыки блюда — отдельная сущность от Tag (характеристик блюда):
    другое назначение (продвижение, а не описание состава/диеты), потенциально другое
    отображение в интерфейсе (акцентные бейджи), и набор значений эволюционирует
    независимо от характеристик."""

    NEW = 'new'
    HIT = 'hit'
    CHEF_CHOICE = 'chef_choice'
    SEASONAL = 'seasonal'
    RECOMMENDED = 'recommended'


class MarketingLabel(models.Model):
    slug = models.CharField(
        max_length=50,
        choices=MarketingLabelCode.choices,
        unique=True,
    )

    class Meta:
        ordering = ['slug']

    def __str__(self):
        return self.slug
