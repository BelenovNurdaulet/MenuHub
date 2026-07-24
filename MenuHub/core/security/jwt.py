from django.conf import settings
from django.middleware.csrf import CsrfViewMiddleware
from rest_framework import exceptions
from rest_framework.response import Response
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken

ACCESS_COOKIE = 'access_token'
REFRESH_COOKIE = 'refresh_token'

_ACCESS_MAX_AGE = 60 * 60
_REFRESH_MAX_AGE = 60 * 60 * 24 * 7

_SAFE_METHODS = ('GET', 'HEAD', 'OPTIONS')


class _CSRFCheck(CsrfViewMiddleware):
    """`CsrfViewMiddleware.process_view` без побочных эффектов middleware — просто
    возвращает причину отказа (или None), чтобы вызвать её вручную из authenticate().
    DRF-вьюхи по умолчанию csrf_exempt (это делает APIView.as_view), поэтому
    сама middleware в MIDDLEWARE запросы к API никогда не блокирует — CSRF для
    cookie-based JWT приходится проверять здесь же, где мы знаем, что запрос
    аутентифицирован через cookie, а не через заголовок."""

    def _reject(self, request, reason):
        return reason


def _enforce_csrf(request) -> None:
    check = _CSRFCheck(lambda r: None)
    check.process_request(request)
    reason = check.process_view(request, None, (), {})
    if reason:
        raise exceptions.PermissionDenied(f'CSRF Failed: {reason}')


class CookieJWTAuthentication(JWTAuthentication):
    def authenticate(self, request):
        access_token = request.COOKIES.get(ACCESS_COOKIE)
        if not access_token:
            return None
        try:
            validated_token = self.get_validated_token(access_token)
        except InvalidToken:
            return None
        user = self.get_user(validated_token)
        # Аутентификация полностью на httpOnly-cookie (не на заголовке Authorization),
        # поэтому — как и для SessionAuthentication — нужна отдельная CSRF-проверка
        # для мутирующих запросов (double-submit: cookie `csrftoken` + заголовок
        # X-CSRFToken, который выставляет фронт из packages/api-client/src/csrf.ts).
        if request.method not in _SAFE_METHODS:
            _enforce_csrf(request)
        return user, validated_token


def set_auth_cookies(response: Response, tokens: dict) -> None:
    secure = getattr(settings, 'COOKIE_SECURE', False)
    _set_cookie(response, ACCESS_COOKIE, tokens['access'], _ACCESS_MAX_AGE, secure)
    _set_cookie(response, REFRESH_COOKIE, tokens['refresh'], _REFRESH_MAX_AGE, secure)


def clear_auth_cookies(response: Response) -> None:
    response.delete_cookie(ACCESS_COOKIE)
    response.delete_cookie(REFRESH_COOKIE)


def _set_cookie(response: Response, name: str, value: str, max_age: int, secure: bool) -> None:
    response.set_cookie(name, value, max_age=max_age, httponly=True, secure=secure, samesite='Lax')
