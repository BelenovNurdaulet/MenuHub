from rest_framework import viewsets
from rest_framework.permissions import AllowAny

from MenuHub.permissions import IsAdmin
from .models import Category
from .schemas import category_schema
from .serializers import CategoryCreateRequest, CategoryResponse, CategoryUpdateRequest


@category_schema
class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.select_related('menu').all()
    http_method_names = ['get', 'post', 'patch', 'delete']

    def get_permissions(self):
        if self.action in ('create', 'partial_update', 'destroy'):
            return [IsAdmin()]
        return [AllowAny()]

    def get_serializer_class(self):
        if self.action == 'create':
            return CategoryCreateRequest
        if self.action == 'partial_update':
            return CategoryUpdateRequest
        return CategoryResponse
