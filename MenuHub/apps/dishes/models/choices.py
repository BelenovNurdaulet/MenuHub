from django.db import models


class PriceUnit(models.TextChoices):
    PIECE = 'piece', 'За штуку'
    KG = 'kg', 'За килограмм'
    LITER = 'liter', 'За литр'
    PACK = 'pack', 'За упаковку'
    PORTION = 'portion', 'За порцию'
    PER_100G = 'per_100g', 'За 100 грамм'


class AmountUnit(models.TextChoices):
    LITER = 'l', 'л'
    MILLILITER = 'ml', 'мл'
    KILOGRAM = 'kg', 'кг'
    GRAM = 'g', 'г'
    PIECE = 'piece', 'шт.'
