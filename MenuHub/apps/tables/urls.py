from rest_framework.routers import DefaultRouter

from .views import TableGroupViewSet, TableRequestTypeViewSet, TableRequestViewSet, TableViewSet

router = DefaultRouter()
router.register('types', TableRequestTypeViewSet, basename='table-types')
router.register('requests', TableRequestViewSet, basename='table-requests')
router.register('groups', TableGroupViewSet, basename='table-groups')
router.register('', TableViewSet, basename='tables')

urlpatterns = router.urls
