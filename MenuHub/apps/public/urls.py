from django.urls import path

from .views import PublicRestaurantMenuView, PublicRestaurantProfileView

urlpatterns = [
    path('<slug:slug>/profile/', PublicRestaurantProfileView.as_view(), name='public-restaurant-profile'),
    path('<slug:slug>/menu/', PublicRestaurantMenuView.as_view(), name='public-restaurant-menu'),
]
