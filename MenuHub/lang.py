SUPPORTED_LANGS = ('ru', 'kz', 'en')
DEFAULT_LANG = 'ru'


def get_lang(request) -> str:
    if request is None:
        return DEFAULT_LANG
    lang = request.query_params.get('lang', DEFAULT_LANG)
    return lang if lang in SUPPORTED_LANGS else DEFAULT_LANG


def localized(obj, field: str, lang: str) -> str:
    """Return obj.{field}_{lang}, falling back to _ru if the requested lang is empty."""
    value = getattr(obj, f'{field}_{lang}', '') or ''
    return value or getattr(obj, f'{field}_ru', '') or ''
