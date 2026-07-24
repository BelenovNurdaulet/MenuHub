from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework.routers import DefaultRouter

from MenuHub.apps.restaurants.views import (
    RestaurantContactViewSet,
    RestaurantSettingsView,
    RestaurantSocialLinksView,
    RestaurantWorkingHoursView,
)

contacts_router = DefaultRouter()
contacts_router.register('', RestaurantContactViewSet, basename='restaurant-contacts')

# URL-паттерны, специфичные для конкретного ресторана
tenant_urlpatterns = [
    path('settings/', RestaurantSettingsView.as_view(), name='restaurant-settings'),
    path('settings/working-hours/', RestaurantWorkingHoursView.as_view(), name='restaurant-working-hours'),
    path('settings/social-links/', RestaurantSocialLinksView.as_view(), name='restaurant-social-links'),
    path('settings/contacts/', include(contacts_router.urls)),
    path('users/', include('MenuHub.apps.users.urls')),
    path('menus/', include('MenuHub.apps.menus.urls')),
    path('categories/', include('MenuHub.apps.categories.urls')),
    path('dishes/', include('MenuHub.apps.dishes.urls')),
    path('promotions/', include('MenuHub.apps.promotions.urls')),
    path('tables/', include('MenuHub.apps.tables.urls')),
]

urlpatterns = [
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    # Глобальные маршруты (не привязаны к ресторану)
    path('api/auth/', include('MenuHub.apps.authentication.urls')),
    path('api/restaurants/', include('MenuHub.apps.restaurants.urls')),
    path('api/users/', include('MenuHub.apps.users.urls_global')),
    path('api/public/', include('MenuHub.apps.public.urls')),
    # Tenant-маршруты: /api/<restaurant_id>/...
    path('api/<int:restaurant_id>/', include(tenant_urlpatterns)),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
