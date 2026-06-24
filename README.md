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

**2. Run**
```bash
docker-compose up --build
```

On first start, migrations run automatically and a default admin is created:
- username: `admin`
- password: `123456`

## API

| URL | Description |
|-----|-------------|
| `http://localhost:8000/api/docs/` | Swagger UI |
| `http://localhost:8000/api/schema/` | OpenAPI schema |
| `http://localhost:8000/api/v1/auth/` | Auth endpoints |
| `http://localhost:8000/api/v1/users/` | Users endpoints |

### Authentication

All protected endpoints require an `access_token` HttpOnly cookie.

1. `POST /api/v1/auth/login/` — returns user data, sets cookies
2. Use the cookie automatically on subsequent requests
3. `POST /api/v1/auth/refresh/` — refreshes the access token (reads from cookie)
4. `POST /api/v1/auth/logout/` — clears cookies and blacklists the refresh token
