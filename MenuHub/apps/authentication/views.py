from django.conf import settings
from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from MenuHub.apps.users.serializers import UserSerializer
from .serializers import ErrorSerializer, LoginSerializer, MessageSerializer
from .services import AuthService

ACCESS_COOKIE = 'access_token'
REFRESH_COOKIE = 'refresh_token'


def _set_auth_cookies(response: Response, tokens: dict) -> None:
    secure = getattr(settings, 'COOKIE_SECURE', False)
    response.set_cookie(
        ACCESS_COOKIE,
        tokens['access'],
        max_age=60 * 60,
        httponly=True,
        secure=secure,
        samesite='Lax',
    )
    response.set_cookie(
        REFRESH_COOKIE,
        tokens['refresh'],
        max_age=60 * 60 * 24 * 7,
        httponly=True,
        secure=secure,
        samesite='Lax',
    )


def _clear_auth_cookies(response: Response) -> None:
    response.delete_cookie(ACCESS_COOKIE)
    response.delete_cookie(REFRESH_COOKIE)


class LoginView(APIView):
    permission_classes = [AllowAny]

    @extend_schema(
        tags=['Auth'],
        summary='Вход в систему',
        description=(
            'Аутентифицирует пользователя и устанавливает '
            '**HttpOnly cookies**: `access_token` (1 час) и `refresh_token` (7 дней).\n\n'
            'Токены **не возвращаются в теле ответа** — они передаются браузеру через cookies.'
        ),
        request=LoginSerializer,
        responses={
            200: UserSerializer,
            401: OpenApiResponse(response=ErrorSerializer, description='Неверный логин или пароль'),
        },
    )
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            user, tokens = AuthService.login(**serializer.validated_data)
        except ValueError as e:
            return Response({'detail': str(e)}, status=status.HTTP_401_UNAUTHORIZED)
        response = Response(UserSerializer(user).data)
        _set_auth_cookies(response, tokens)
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
            200: MessageSerializer,
            401: OpenApiResponse(response=ErrorSerializer, description='Refresh токен отсутствует или истёк'),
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
        _set_auth_cookies(response, tokens)
        return response


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Auth'],
        summary='Текущий пользователь',
        description='Возвращает данные аутентифицированного пользователя. Требует `access_token` cookie.',
        responses={
            200: UserSerializer,
            401: OpenApiResponse(response=ErrorSerializer, description='Не аутентифицирован'),
        },
    )
    def get(self, request):
        return Response(UserSerializer(request.user).data)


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
            401: OpenApiResponse(response=ErrorSerializer, description='Не аутентифицирован'),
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
        _clear_auth_cookies(response)
        return response
