from rest_framework.routers import DefaultRouter

from .views import RestaurantViewSet


router = DefaultRouter()
router.register('', RestaurantViewSet, basename='restaurants')

urlpatterns = router.urls
