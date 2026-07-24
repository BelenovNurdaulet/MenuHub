from django.middleware.csrf import get_token
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from MenuHub.apps.users.serializers import UserResponse
from MenuHub.core.security.jwt import REFRESH_COOKIE, clear_auth_cookies, set_auth_cookies
from .schemas import login_schema, logout_schema, me_schema, refresh_schema
from .serializers import LoginRequest
from .services import AuthService


class LoginView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'auth_login'

    @login_schema
    def post(self, request):
        serializer = LoginRequest(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            user, tokens = AuthService.login(**serializer.validated_data)
        except ValueError as e:
            return Response({'detail': str(e)}, status=status.HTTP_401_UNAUTHORIZED)
        response = Response(UserResponse(user).data)
        set_auth_cookies(response, tokens)
        # Форсируем выдачу csrftoken-cookie сразу при логине, чтобы фронт мог
        # прочитать его и подставлять в X-CSRFToken на мутирующих запросах
        # (см. CookieJWTAuthentication.enforce_csrf).
        get_token(request)
        return response


class RefreshTokenView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'auth_refresh'

    @refresh_schema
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

    @me_schema
    def get(self, request):
        from MenuHub.apps.users.models import User
        user = User.objects.select_related('restaurant').get(pk=request.user.pk)
        if user.restaurant_id and not user.restaurant.is_active:
            return Response({'detail': 'Ресторан отключён.'}, status=status.HTTP_403_FORBIDDEN)
        # /me/ вызывается фронтом на каждой загрузке приложения — удобное место
        # гарантированно освежить csrftoken-cookie (см. LoginView.post).
        get_token(request)
        return Response(UserResponse(user).data)


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    @logout_schema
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
