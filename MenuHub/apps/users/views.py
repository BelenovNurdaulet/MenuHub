from drf_spectacular.utils import OpenApiResponse, extend_schema, extend_schema_view
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from MenuHub.permissions import IsAdmin
from MenuHub.serializers import DetailResponse
from .models import User
from .serializers import SetPasswordRequest, UserCreateRequest, UserResponse, UserUpdateRequest


@extend_schema_view(
    list=extend_schema(
        tags=['Users'],
        summary='Список пользователей',
        description='Возвращает список всех пользователей системы.',
        responses={200: UserResponse(many=True)},
    ),
    create=extend_schema(
        tags=['Users'],
        summary='Создать пользователя',
        description='Создаёт нового пользователя. Пароль хэшируется автоматически.',
        request=UserCreateRequest,
        responses={
            201: UserResponse,
            400: OpenApiResponse(response=DetailResponse, description='Ошибка валидации'),
        },
    ),
    retrieve=extend_schema(
        tags=['Users'],
        summary='Получить пользователя',
        description='Возвращает данные пользователя по `id`.',
        responses={
            200: UserResponse,
            404: OpenApiResponse(response=DetailResponse, description='Пользователь не найден'),
        },
    ),
    partial_update=extend_schema(
        tags=['Users'],
        summary='Обновить пользователя',
        description='Частичное обновление данных пользователя.',
        request=UserUpdateRequest,
        responses={
            200: UserResponse,
            400: OpenApiResponse(response=DetailResponse, description='Ошибка валидации'),
            404: OpenApiResponse(response=DetailResponse, description='Пользователь не найден'),
        },
    ),
    destroy=extend_schema(
        tags=['Users'],
        summary='Удалить пользователя',
        description='Удаляет пользователя по `id`.',
        responses={
            204: OpenApiResponse(description='Пользователь удалён'),
            404: OpenApiResponse(response=DetailResponse, description='Пользователь не найден'),
        },
    ),
)
class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all().order_by('id')
    http_method_names = ['get', 'post', 'patch', 'delete']
    permission_classes = [IsAdmin]

    def get_serializer_class(self):
        if self.action == 'create':
            return UserCreateRequest
        if self.action == 'partial_update':
            return UserUpdateRequest
        if self.action == 'set_password':
            return SetPasswordRequest
        return UserResponse

    @extend_schema(
        tags=['Users'],
        summary='Сменить пароль пользователя',
        request=SetPasswordRequest,
        responses={
            204: OpenApiResponse(description='Пароль изменён'),
            404: OpenApiResponse(response=DetailResponse, description='Пользователь не найден'),
        },
    )
    @action(detail=True, methods=['post'], url_path='set-password')
    def set_password(self, request, pk=None):
        user = self.get_object()
        serializer = SetPasswordRequest(data=request.data)
        serializer.is_valid(raise_exception=True)
        user.set_password(serializer.validated_data['password'])
        user.save(update_fields=['password'])
        return Response(status=status.HTTP_204_NO_CONTENT)
