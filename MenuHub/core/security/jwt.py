from django.conf import settings
from rest_framework.response import Response
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken

ACCESS_COOKIE = 'access_token'
REFRESH_COOKIE = 'refresh_token'

_ACCESS_MAX_AGE = 60 * 60
_REFRESH_MAX_AGE = 60 * 60 * 24 * 7


class CookieJWTAuthentication(JWTAuthentication):
    def authenticate(self, request):
        access_token = request.COOKIES.get(ACCESS_COOKIE)
        if not access_token:
            return None
        try:
            validated_token = self.get_validated_token(access_token)
        except InvalidToken:
            return None
        return self.get_user(validated_token), validated_token


def set_auth_cookies(response: Response, tokens: dict) -> None:
    secure = getattr(settings, 'COOKIE_SECURE', False)
    _set_cookie(response, ACCESS_COOKIE, tokens['access'], _ACCESS_MAX_AGE, secure)
    _set_cookie(response, REFRESH_COOKIE, tokens['refresh'], _REFRESH_MAX_AGE, secure)


def clear_auth_cookies(response: Response) -> None:
    response.delete_cookie(ACCESS_COOKIE)
    response.delete_cookie(REFRESH_COOKIE)


def _set_cookie(response: Response, name: str, value: str, max_age: int, secure: bool) -> None:
    response.set_cookie(name, value, max_age=max_age, httponly=True, secure=secure, samesite='Lax')
