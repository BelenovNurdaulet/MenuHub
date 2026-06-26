from rest_framework.routers import DefaultRouter

from .views import DishVariantViewSet, DishViewSet

router = DefaultRouter()
router.register('', DishViewSet, basename='dishes')
router.register('variants', DishVariantViewSet, basename='dish-variants')

urlpatterns = router.urls
