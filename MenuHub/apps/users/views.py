from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.filters import SearchFilter
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from MenuHub.core.http.pagination import StandardPagination
from MenuHub.core.http.permissions import IsAdmin, IsSuperAdmin
from MenuHub.core.security.jwt import set_auth_cookies
from .models import User
from .schemas import bulk_delete_schema, bulk_status_schema, global_user_schema, set_password_schema, user_schema
from .serializers import (
    BulkDeleteResponse,
    BulkStatusResponse,
    BulkUserIdsRequest,
    BulkUserStatusRequest,
    SetPasswordRequest,
    UserCreateRequest,
    UserListResponse,
    UserResponse,
    UserUpdateRequest,
    is_first_superadmin,
)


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
            queryset = User.objects.select_related('restaurant').all().order_by('id')
        else:
            restaurant = getattr(self.request, 'restaurant', None)
            if restaurant is None:
                return User.objects.none()
            queryset = User.objects.filter(restaurant=restaurant).select_related('restaurant').order_by('id')

        role = self.request.query_params.get('role')
        if role:
            queryset = queryset.filter(role=role)
        return queryset

    def get_serializer_class(self):
        if self.action == 'list':
            return UserListResponse
        if self.action == 'create':
            return UserCreateRequest
        if self.action == 'partial_update':
            return UserUpdateRequest
        if self.action == 'set_password':
            return SetPasswordRequest
        if self.action == 'bulk_delete':
            return BulkUserIdsRequest
        if self.action == 'bulk_status':
            return BulkUserStatusRequest
        return UserResponse

    def perform_create(self, serializer):
        restaurant = getattr(self.request, 'restaurant', None)
        serializer.save(restaurant=restaurant)

    def perform_destroy(self, instance):
        if is_first_superadmin(instance):
            raise PermissionDenied('Нельзя удалить первого суперадмина.')
        instance.delete()

    @set_password_schema
    @action(detail=True, methods=['post'], url_path='set-password')
    def set_password(self, request, pk=None, **kwargs):
        user = self.get_object()
        serializer = SetPasswordRequest(data=request.data)
        serializer.is_valid(raise_exception=True)
        user.set_password(serializer.validated_data['password'])
        user.save(update_fields=['password', 'updated_at'])
        response = Response(status=status.HTTP_204_NO_CONTENT)
        if user.pk == request.user.pk:
            # Смена пароля отзывает все токены; свою текущую сессию сохраняем.
            refresh = RefreshToken.for_user(user)
            set_auth_cookies(response, {'access': str(refresh.access_token), 'refresh': str(refresh)})
        return response

    @bulk_delete_schema
    @action(detail=False, methods=['post'], url_path='bulk-delete')
    def bulk_delete(self, request, **kwargs):
        serializer = BulkUserIdsRequest(data=request.data)
        serializer.is_valid(raise_exception=True)
        ids = serializer.validated_data['ids']

        queryset = self.get_queryset().filter(id__in=ids)
        first_superadmin = User.objects.filter(role=User.Role.SUPERADMIN).order_by('id').first()
        protected_id = first_superadmin.pk if first_superadmin else None
        deletable = queryset.exclude(pk=protected_id) if protected_id else queryset

        deleted_ids = list(deletable.values_list('id', flat=True))
        deletable.delete()
        skipped_ids = [i for i in ids if i not in deleted_ids]
        return Response(BulkDeleteResponse({'deleted_ids': deleted_ids, 'skipped_ids': skipped_ids}).data)

    @bulk_status_schema
    @action(detail=False, methods=['post'], url_path='bulk-status')
    def bulk_status(self, request, **kwargs):
        serializer = BulkUserStatusRequest(data=request.data)
        serializer.is_valid(raise_exception=True)
        ids = serializer.validated_data['ids']
        is_active = serializer.validated_data['is_active']

        queryset = self.get_queryset().filter(id__in=ids)
        if not is_active:
            first_superadmin = User.objects.filter(role=User.Role.SUPERADMIN).order_by('id').first()
            if first_superadmin:
                queryset = queryset.exclude(pk=first_superadmin.pk)

        updated_ids = list(queryset.values_list('id', flat=True))
        queryset.update(is_active=is_active)
        skipped_ids = [i for i in ids if i not in updated_ids]
        return Response(BulkStatusResponse({'updated_ids': updated_ids, 'skipped_ids': skipped_ids}).data)


@global_user_schema
class GlobalUserViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [IsSuperAdmin]
    pagination_class = StandardPagination
    filter_backends = [SearchFilter]
    search_fields = ['username', 'first_name', 'last_name']
    serializer_class = UserListResponse

    def get_queryset(self):
        queryset = User.objects.select_related('restaurant').all().order_by('id')

        restaurant_id = self.request.query_params.get('restaurant_id')
        if restaurant_id:
            queryset = queryset.filter(restaurant_id=restaurant_id)

        role = self.request.query_params.get('role')
        if role:
            queryset = queryset.filter(role=role)
        return queryset

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return UserResponse
        return UserListResponse
