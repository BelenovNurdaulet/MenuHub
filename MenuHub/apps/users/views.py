from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.filters import SearchFilter
from rest_framework.response import Response

from MenuHub.core.http.pagination import StandardPagination
from MenuHub.core.http.permissions import IsAdmin
from .models import User
from .schemas import set_password_schema, user_schema
from .serializers import SetPasswordRequest, UserCreateRequest, UserListResponse, UserResponse, UserUpdateRequest


@user_schema
class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all().order_by('id')
    http_method_names = ['get', 'post', 'patch', 'delete']
    permission_classes = [IsAdmin]
    pagination_class = StandardPagination
    filter_backends = [SearchFilter]
    search_fields = ['username', 'first_name', 'last_name']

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

    @set_password_schema
    @action(detail=True, methods=['post'], url_path='set-password')
    def set_password(self, request, pk=None):
        user = self.get_object()
        serializer = SetPasswordRequest(data=request.data)
        serializer.is_valid(raise_exception=True)
        user.set_password(serializer.validated_data['password'])
        user.save(update_fields=['password', 'updated_at'])
        return Response(status=status.HTTP_204_NO_CONTENT)
