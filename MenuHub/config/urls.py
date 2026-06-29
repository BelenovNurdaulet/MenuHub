from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from MenuHub.apps.restaurants.views import SettingsView

# URL-паттерны, специфичные для конкретного ресторана
tenant_urlpatterns = [
    path('users/', include('MenuHub.apps.users.urls')),
    path('menus/', include('MenuHub.apps.menus.urls')),
    path('categories/', include('MenuHub.apps.categories.urls')),
    path('dishes/', include('MenuHub.apps.dishes.urls')),
    path('promotions/', include('MenuHub.apps.promotions.urls')),
    path('tables/', include('MenuHub.apps.tables.urls')),
    path('settings/', SettingsView.as_view(), name='settings'),
]

urlpatterns = [
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    # Глобальные маршруты (не привязаны к ресторану)
    path('api/auth/', include('MenuHub.apps.authentication.urls')),
    path('api/restaurants/', include('MenuHub.apps.restaurants.urls')),
    # Tenant-маршруты: /api/<restaurant_slug>/...
    path('api/<slug:restaurant_slug>/', include(tenant_urlpatterns)),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
