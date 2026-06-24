from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from MenuHub.apps.users.serializers import UserResponse
from .jwt import REFRESH_COOKIE, clear_auth_cookies, set_auth_cookies
from MenuHub.serializers import DetailResponse
from .serializers import LoginRequest
from .services import AuthService


class LoginView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        tags=['Auth'],
        summary='Вход в систему',
        description=(
            'Аутентифицирует пользователя и устанавливает '
            '**HttpOnly cookies**: `access_token` (1 час) и `refresh_token` (7 дней).\n\n'
            'Токены **не возвращаются в теле ответа** - они передаются браузеру через cookies.'
        ),
        request=LoginRequest,
        responses={
            200: UserResponse,
            401: OpenApiResponse(response=DetailResponse, description='Неверный логин или пароль'),
        },
    )
    def post(self, request):
        serializer = LoginRequest(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            user, tokens = AuthService.login(**serializer.validated_data)
        except ValueError as e:
            return Response({'detail': str(e)}, status=status.HTTP_401_UNAUTHORIZED)
        response = Response(UserResponse(user).data)
        set_auth_cookies(response, tokens)
        return response


class RefreshTokenView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        tags=['Auth'],
        summary='Обновление access токена',
        description=(
            'Читает `refresh_token` из **HttpOnly cookie**, '
            'выдаёт новую пару токенов и обновляет cookies.\n\n'
            'Тело запроса не требуется.'
        ),
        request=None,
        responses={
            200: DetailResponse,
            401: OpenApiResponse(response=DetailResponse, description='Refresh токен отсутствует или истёк'),
        },
    )
    def post(self, request):
        refresh_token = request.COOKIES.get(REFRESH_COOKIE)
        if not refresh_token:
            return Response({'detail': 'Refresh токен не найден.'}, status=status.HTTP_401_UNAUTHORIZED)
        try:
            tokens = AuthService.refresh(refresh_token)
        except ValueError as e:
            return Response({'detail': str(e)}, status=status.HTTP_401_UNAUTHORIZED)
        response = Response({'detail': 'Токен обновлён.'})
        set_auth_cookies(response, tokens)
        return response


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Auth'],
        summary='Текущий пользователь',
        description='Возвращает данные аутентифицированного пользователя. Требует `access_token` cookie.',
        responses={
            200: UserResponse,
            401: OpenApiResponse(response=DetailResponse, description='Не аутентифицирован'),
        },
    )
    def get(self, request):
        return Response(UserResponse(request.user).data)


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Auth'],
        summary='Выход из системы',
        description=(
            'Помещает `refresh_token` из cookie в чёрный список и удаляет оба cookies.\n\n'
            'Тело запроса не требуется.'
        ),
        request=None,
        responses={
            204: OpenApiResponse(description='Успешный выход'),
            401: OpenApiResponse(response=DetailResponse, description='Не аутентифицирован'),
        },
    )
    def post(self, request):
        refresh_token = request.COOKIES.get(REFRESH_COOKIE)
        if refresh_token:
            try:
                AuthService.logout(refresh_token)
            except ValueError:
                pass
        response = Response(status=status.HTTP_204_NO_CONTENT)
        clear_auth_cookies(response)
        return response
