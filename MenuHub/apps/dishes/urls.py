from rest_framework.routers import DefaultRouter

from .views import DishVariantViewSet, DishViewSet

router = DefaultRouter()
router.register('variants', DishVariantViewSet, basename='dish-variants')
router.register('', DishViewSet, basename='dishes')

urlpatterns = router.urls
