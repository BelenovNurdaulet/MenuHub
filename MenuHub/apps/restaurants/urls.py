from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import RestaurantViewSet, RestaurantSettingsView


router = DefaultRouter()
router.register('', RestaurantViewSet, basename='restaurants')

urlpatterns = router.urls + [
    path('settings/', RestaurantSettingsView.as_view(), name='restaurant-settings'),
]
