from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/auth/', include('MenuHub.apps.authentication.urls')),
    path('api/users/', include('MenuHub.apps.users.urls')),
    path('api/tables/', include('MenuHub.apps.tables.urls')),
    path('api/settings/', include('MenuHub.apps.settings.urls')),
]
