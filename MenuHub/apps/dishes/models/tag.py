import uuid

from django.db import models


class TagCode(models.TextChoices):
    SPICY = 'spicy'
    HALAL = 'halal'
    VEGETARIAN = 'vegetarian'
    VEGAN = 'vegan'
    GLUTEN_FREE = 'gluten_free'
    LACTOSE_FREE = 'lactose_free'

    NEW = 'new'
    HIT = 'hit'
    CHEF_CHOICE = 'chef_choice'
    SEASONAL = 'seasonal'
    RECOMMENDED = 'recommended'

    COLD = 'cold'
    HOT = 'hot'
    ALCOHOLIC = 'alcoholic'
    NON_ALCOHOLIC = 'non_alcoholic'

    KIDS = 'kids'
    SUGAR_FREE = 'sugar_free'


class Tag(models.Model):
    # UUID PK для консистентности, но доступ всегда через slug
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    slug = models.CharField(
        max_length=50,
        choices=TagCode.choices,
        unique=True,
    )

    class Meta:
        ordering = ['slug']

    def __str__(self):
        return self.slug
