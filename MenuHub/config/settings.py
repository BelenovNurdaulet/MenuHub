import os
from datetime import timedelta
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent

# Этим ключом подписываются JWT: зная его, можно выпустить токен суперадмина. Поэтому
# запасного значения нет — без своего ключа приложение не стартует.
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', '')
if not SECRET_KEY or SECRET_KEY == 'your-secret-key-here' or SECRET_KEY.startswith('django-insecure-'):
    raise ImproperlyConfigured(
        'Задайте свой DJANGO_SECRET_KEY в .env. Сгенерировать: '
        'python -c "import secrets; print(secrets.token_urlsafe(50))"'
    )

DEBUG = os.environ.get('DJANGO_DEBUG', 'False') == 'True'

_allowed_hosts_env = os.environ.get('ALLOWED_HOSTS', '')
if _allowed_hosts_env:
    ALLOWED_HOSTS = [h.strip() for h in _allowed_hosts_env.split(',')]
else:
    # В dev пускаем с любого хоста (в т.ч. по LAN IP с телефона), в проде ALLOWED_HOSTS обязателен через env.
    ALLOWED_HOSTS = ['*'] if DEBUG else []

INSTALLED_APPS = [
    'corsheaders',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'rest_framework_simplejwt.token_blacklist',
    'drf_spectacular',
    'MenuHub.apps.restaurants.apps.RestaurantsConfig',
    'MenuHub.apps.users.apps.UsersConfig',
    'MenuHub.apps.authentication.apps.AuthenticationConfig',
    'MenuHub.apps.categories.apps.CategoriesConfig',
    'MenuHub.apps.dishes.apps.DishesConfig',
    'MenuHub.apps.menus.apps.MenusConfig',
    'MenuHub.apps.promotions.apps.PromotionsConfig',
    'MenuHub.apps.tables.apps.TablesConfig',
    'MenuHub.apps.public.apps.PublicConfig',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'MenuHub.core.middleware.tenant.TenantMiddleware',
]

ROOT_URLCONF = 'MenuHub.config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'MenuHub.config.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ.get('POSTGRES_DB', 'menuhub'),
        'USER': os.environ.get('POSTGRES_USER', 'postgres'),
        'PASSWORD': os.environ.get('POSTGRES_PASSWORD', 'postgres'),
        'HOST': os.environ.get('POSTGRES_HOST', 'localhost'),
        'PORT': os.environ.get('POSTGRES_PORT', '5432'),
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'en-us'

# Часовой пояс заведений: по нему начинаются и заканчиваются меню и акции, а гостевое
# приложение считает «открыто/закрыто». В базе время по-прежнему хранится в UTC.
TIME_ZONE = os.environ.get('RESTAURANT_TIME_ZONE') or 'Asia/Almaty'

USE_I18N = True

USE_TZ = True

STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Используется только для Django-internal моделей (sessions, admin logs и т.д.)
# Все бизнес-модели используют явный UUID PK через BaseModel
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

AUTH_USER_MODEL = 'users.User'

# Ключ сервера гостевого меню, см. core/http/throttling.py. Пусто — исключения из лимита нет.
SSR_INTERNAL_KEY = os.environ.get('SSR_INTERNAL_KEY', '')

REST_FRAMEWORK = {
    'DEFAULT_SCHEMA_CLASS': 'drf_spectacular.openapi.AutoSchema',
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'MenuHub.core.security.jwt.CookieJWTAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    # Сколько доверенных прокси стоит перед Django (сейчас один — nginx). Без этого DRF
    # берёт для лимитов весь X-Forwarded-For, который клиент подделывает, обходя лимит.
    # Если перед nginx появится ещё балансировщик/CDN — увеличить через env.
    'NUM_PROXIES': int(os.environ.get('TRUSTED_PROXY_COUNT', '1')),
    # Скоупы применяются точечно через throttle_scope на вьюхах (сейчас — login/refresh);
    # без явного throttle_classes на вьюхе троттлинг не действует.
    'DEFAULT_THROTTLE_RATES': {
        'auth_login': '10/min',
        'auth_refresh': '30/min',
        # Публичные /api/public/<slug>/{profile,menu}/ — щедрее логина, т.к. это
        # легитимный высокочастотный трафик (посетители одного ресторана на общем
        # Wi-Fi делят один внешний IP), но всё ещё ограничено против скрейпинга.
        'public_read': '120/min',
        # /api/public/tables/<token>/ — резолв QR стола, дёргается один раз за визит
        # (при сканировании), поэтому щедрость не нужна, но и не login-строгость.
        'public_table_lookup': '30/min',
        # Анонимное создание TableRequest (AllowAny — гость зовёт официанта по токену
        # стола, см. TableRequestViewSet.create) — без лимита это открытый вектор
        # спама в очередь официанта, т.к. эндпоинт не требует авторизации.
        'table_request_create': '10/min',
    },
}

COOKIE_SECURE = os.environ.get('COOKIE_SECURE', 'False') == 'True'

# CORS — в dev разрешены localhost и любой приватный LAN-адрес (доступ с телефона/др.
# устройства по Wi-Fi: 192.168.x.x, 10.x.x.x, 172.16-31.x.x), в prod задаётся через env.
CORS_ALLOW_CREDENTIALS = True
_cors_origins_env = os.environ.get('CORS_ALLOWED_ORIGINS', '')
if _cors_origins_env:
    CORS_ALLOWED_ORIGINS = [o.strip() for o in _cors_origins_env.split(',')]
    # Нужно для CSRF-проверки (см. core/security/jwt.py): в проде фронт и бэк на разных
    # origin'ах, и Django сверяет Referer с этим списком для HTTPS-запросов.
    CSRF_TRUSTED_ORIGINS = CORS_ALLOWED_ORIGINS
else:
    CORS_ALLOWED_ORIGIN_REGEXES = [
        r'^http://localhost:\d+$',
        r'^http://127\.0\.0\.1:\d+$',
        r'^http://192\.168\.\d{1,3}\.\d{1,3}:\d+$',
        r'^http://10\.\d{1,3}\.\d{1,3}\.\d{1,3}:\d+$',
        r'^http://172\.(1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3}:\d+$',
    ]
    # В dev — plain HTTP, Django пропускает Referer-проверку CSRF для не-HTTPS запросов,
    # так что CSRF_TRUSTED_ORIGINS тут не нужен.

REDIS_URL = os.environ.get('REDIS_URL', 'redis://localhost:6379/1')

CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': REDIS_URL,
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
        },
        # Общий кеш между воркерами gunicorn/инстансами — важно не только для публичного
        # payload'а меню (core/cache/public.py), но и для DRF ScopedRateThrottle на
        # /api/auth/login|refresh: счётчики троттлинга живут в этом же CACHES['default'],
        # и без общего backend'а (LocMemCache по умолчанию) лимит считался бы отдельно
        # в каждом воркере.
        'TIMEOUT': 300,
    },
}

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=60),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
    # Кладёт в токен отпечаток пароля: после смены пароля старые токены недействительны.
    'CHECK_REVOKE_TOKEN': True,
}

SPECTACULAR_SETTINGS = {
    'TITLE': 'MenuHub API',
    'DESCRIPTION': (
        'REST API для системы управления рестораном.\n\n'
        '**Аутентификация:** HttpOnly cookies.\n\n'
        'Выполните `POST /api/auth/login/` — сервер установит cookies '
        '`access_token` (1 час) и `refresh_token` (7 дней) автоматически.\n\n'
        'Для обновления токена используйте `POST /api/auth/refresh/`.'
    ),
    'VERSION': '1.0.0',
    'SERVE_INCLUDE_SCHEMA': False,
    'SORT_OPERATIONS': False,
    'TAGS': [
        {'name': 'Auth', 'description': 'Аутентификация и управление сессией'},
        {'name': 'Restaurants', 'description': 'Управление ресторанами (только SuperAdmin)'},
        {'name': 'Users', 'description': 'Управление пользователями ресторана'},
    ],
    'SECURITY': [{'bearerAuth': []}],
    'COMPONENTS': {
        'securitySchemes': {
            'bearerAuth': {
                'type': 'http',
                'scheme': 'bearer',
                'bearerFormat': 'JWT',
            }
        }
    },
}
