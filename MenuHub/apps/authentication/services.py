from django.contrib.auth import authenticate
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from MenuHub.apps.users.models import User


class AuthService:
    @staticmethod
    def login(username: str, password: str) -> tuple:
        user = authenticate(username=username, password=password)

        if not user:
            raise ValueError('Неверный логин или пароль.')
        if not user.is_active:
            raise ValueError('Пользователь отключён.')
        refresh = RefreshToken.for_user(user)
        tokens = {
            'access': str(refresh.access_token),
            'refresh': str(refresh),
        }
        return user, tokens

    @staticmethod
    def logout(refresh_token: str) -> None:
        try:
            token = RefreshToken(refresh_token)
            token.blacklist()
        except TokenError:
            raise ValueError('Невалидный токен.')

    @staticmethod
    def refresh(refresh_token: str) -> dict:
        try:
            token = RefreshToken(refresh_token)
            return {
                'access': str(token.access_token),
                'refresh': str(token),
            }
        except TokenError:
            raise ValueError('Невалидный или истёкший refresh токен.')

    @staticmethod
    def get_me(user: User) -> User:
        return User.objects.get(pk=user.pk)