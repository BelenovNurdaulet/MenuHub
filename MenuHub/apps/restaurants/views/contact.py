from rest_framework import viewsets
from rest_framework.permissions import AllowAny

from MenuHub.core.http.mixins import TenantViewSetMixin
from MenuHub.core.http.permissions import IsAdmin
from ..models import RestaurantContact
from ..schemas import contact_schema
from ..serializers import ContactCreateRequest, ContactResponse, ContactUpdateRequest


@contact_schema
class RestaurantContactViewSet(TenantViewSetMixin, viewsets.ModelViewSet):
    queryset = RestaurantContact.objects.all()
    http_method_names = ['get', 'post', 'patch', 'delete']

    def get_permissions(self):
        if self.action in ('create', 'partial_update', 'destroy'):
            return [IsAdmin()]
        return [AllowAny()]

    def get_serializer_class(self):
        if self.action == 'create':
            return ContactCreateRequest
        if self.action == 'partial_update':
            return ContactUpdateRequest
        return ContactResponse
