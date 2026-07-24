from django.contrib.auth import authenticate
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken


class AuthService:
    @staticmethod
    def login(username: str, password: str) -> tuple:
        user = authenticate(username=username, password=password)
        if not user:
            raise ValueError('Неверный логин или пароль.')
        if not user.is_active:
            raise ValueError('Пользователь отключён.')
        if user.restaurant_id and not user.restaurant.is_active:
            raise ValueError('Ресторан отключён.')
        refresh = RefreshToken.for_user(user)
        return user, {'access': str(refresh.access_token), 'refresh': str(refresh)}

    @staticmethod
    def refresh(refresh_token: str) -> dict:
        try:
            token = RefreshToken(refresh_token)
            return {'access': str(token.access_token), 'refresh': str(token)}
        except TokenError:
            raise ValueError('Невалидный или истёкший refresh токен.')

    @staticmethod
    def logout(refresh_token: str) -> None:
        try:
            RefreshToken(refresh_token).blacklist()
        except TokenError:
            raise ValueError('Невалидный токен.')
