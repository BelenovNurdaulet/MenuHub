from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
                  path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
                  path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
                  path('api/auth/', include('MenuHub.apps.authentication.urls')),
                  path('api/users/', include('MenuHub.apps.users.urls')),
                  path('api/menus/', include('MenuHub.apps.menus.urls')),
                  path('api/categories/', include('MenuHub.apps.categories.urls')),
                  path('api/dishes/', include('MenuHub.apps.dishes.urls')),
                  path('api/promotions/', include('MenuHub.apps.promotions.urls')),
                  path('api/tables/', include('MenuHub.apps.tables.urls')),
                  path('api/settings/', include('MenuHub.apps.settings.urls')),
              ] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
