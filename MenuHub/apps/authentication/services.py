from django.contrib.auth import authenticate
from django.core.cache import cache
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import AuthenticationFailed, InvalidToken, TokenError
from rest_framework_simplejwt.tokens import RefreshToken

ROTATION_GRACE_SECONDS = 30
INVALID_REFRESH = 'Невалидный или истёкший refresh токен.'


class _RotatableRefreshToken(RefreshToken):
    """Проверяет подпись и срок сразу, а отзыв — отдельно (см. AuthService.refresh)."""

    def check_blacklist(self) -> None:
        pass

    def check_not_blacklisted(self) -> None:
        super().check_blacklist()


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
        """
        Меняет refresh-токен на новую пару; старый после этого недействителен.

        Две вкладки могут обновиться одновременно с одним и тем же токеном, поэтому
        только что обменянный токен принимается ещё ROTATION_GRACE_SECONDS секунд.
        """
        try:
            token = _RotatableRefreshToken(refresh_token)
            user = JWTAuthentication().get_user(token)
        except (TokenError, InvalidToken, AuthenticationFailed):
            raise ValueError(INVALID_REFRESH)
        if user.restaurant_id and not user.restaurant.is_active:
            raise ValueError('Ресторан отключён.')

        grace_key = f"auth:rotated:{token['jti']}"
        try:
            token.check_not_blacklisted()
        except TokenError:
            if not cache.get(grace_key):
                raise ValueError(INVALID_REFRESH)
        else:
            # Сначала отметка, потом отзыв: иначе параллельный запрос попал бы в зазор.
            cache.set(grace_key, True, ROTATION_GRACE_SECONDS)
            token.blacklist()

        new_refresh = RefreshToken.for_user(user)
        return {'access': str(new_refresh.access_token), 'refresh': str(new_refresh)}

    @staticmethod
    def logout(refresh_token: str) -> None:
        try:
            RefreshToken(refresh_token).blacklist()
        except TokenError:
            raise ValueError('Невалидный токен.')
