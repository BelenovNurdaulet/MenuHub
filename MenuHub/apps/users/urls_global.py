from rest_framework.routers import DefaultRouter

from .views import GlobalUserViewSet

router = DefaultRouter()
router.register('', GlobalUserViewSet, basename='global-users')

urlpatterns = router.urls
