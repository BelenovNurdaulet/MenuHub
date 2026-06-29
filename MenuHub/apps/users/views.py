from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.filters import SearchFilter
from rest_framework.response import Response

from MenuHub.core.http.pagination import StandardPagination
from MenuHub.core.http.permissions import IsAdmin, IsSuperAdmin
from .models import User
from .schemas import set_password_schema, user_schema
from .serializers import SetPasswordRequest, UserCreateRequest, UserListResponse, UserResponse, UserUpdateRequest


@user_schema
class UserViewSet(viewsets.ModelViewSet):
    http_method_names = ['get', 'post', 'patch', 'delete']
    pagination_class = StandardPagination
    filter_backends = [SearchFilter]
    search_fields = ['username', 'first_name', 'last_name']

    def get_permissions(self):
        return [IsAdmin()]

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser or user.role == 'superadmin':
            return User.objects.select_related('restaurant').all().order_by('id')
        restaurant = getattr(self.request, 'restaurant', None)
        if restaurant is None:
            return User.objects.none()
        return User.objects.filter(restaurant=restaurant).select_related('restaurant').order_by('id')

    def get_serializer_class(self):
        if self.action == 'list':
            return UserListResponse
        if self.action == 'create':
            return UserCreateRequest
        if self.action == 'partial_update':
            return UserUpdateRequest
        if self.action == 'set_password':
            return SetPasswordRequest
        return UserResponse

    def perform_create(self, serializer):
        restaurant = getattr(self.request, 'restaurant', None)
        serializer.save(restaurant=restaurant)

    @set_password_schema
    @action(detail=True, methods=['post'], url_path='set-password')
    def set_password(self, request, pk=None):
        user = self.get_object()
        serializer = SetPasswordRequest(data=request.data)
        serializer.is_valid(raise_exception=True)
        user.set_password(serializer.validated_data['password'])
        user.save(update_fields=['password', 'updated_at'])
        return Response(status=status.HTTP_204_NO_CONTENT)
