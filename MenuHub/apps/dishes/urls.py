from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import DishScheduleView, DishVariantViewSet, DishViewSet

router = DefaultRouter()
router.register('variants', DishVariantViewSet, basename='dish-variants')
router.register('', DishViewSet, basename='dishes')

urlpatterns = [
    path('<int:dish_id>/schedule/', DishScheduleView.as_view(), name='dish-schedule'),
    *router.urls,
]
