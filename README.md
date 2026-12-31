# MenuHub API

REST API for restaurant menu and staff management.

## Stack

- **Python 3.12** + **Django 6**
- **Django REST Framework** + **drf-spectacular** (Swagger)
- **PostgreSQL 16**
- **JWT** via `djangorestframework-simplejwt` (HttpOnly cookies)
- **Docker** + **Docker Compose**

## Project Structure

```
MenuHub/
├── apps/
│   ├── authentication/   # JWT auth (login, logout, me)
│   ├── users/            # User management
│   ├── menus/
│   ├── categories/
│   ├── dishes/
│   ├── tables/
│   ├── promotions/
│   └── settings/
└── config/               # Django settings, urls
```

## Getting Started

**1. Clone and configure**
```bash
git clone <repo-url>
cd MenuHub
cp .env.example .env
```

Fill in `DJANGO_SECRET_KEY` and `ADMIN_PASSWORD` in `.env`: the app does not start without its own secret key.
For local development also set `DJANGO_DEBUG=True`.

**2. Run**
```bash
docker-compose up --build
```

On first start, migrations run automatically and a superadmin is created from
`ADMIN_USERNAME` / `ADMIN_PASSWORD`. There is no default password.

**3. Tests**
```bash
docker compose exec web python manage.py test MenuHub --settings=MenuHub.config.settings_test
```

## API

| URL | Description |
|-----|-------------|
| `http://localhost:8000/api/docs/` | Swagger UI |
| `http://localhost:8000/api/schema/` | OpenAPI schema |
| `http://localhost:8000/api/auth/` | Auth endpoints |
| `http://localhost:8000/api/users/` | Users endpoints |

### Authentication

All protected endpoints require an `access_token` HttpOnly cookie.

1. `POST /api/auth/login/` - returns user data, sets cookies
2. Use the cookie automatically on subsequent requests
3. `POST /api/auth/refresh/` - refreshes the access token (reads from cookie)
4. `POST /api/auth/logout/` - clears cookies and blacklists the refresh token
