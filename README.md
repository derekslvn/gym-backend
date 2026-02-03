# Gym Backend (Django REST)

This is the backend API for the Gym Management Platform. It uses Django + DRF, JWT auth, and QR check-ins.

## Requirements

- Python 3.11+
- PostgreSQL

## Quick Start (Dev)

```powershell
cd gym_backend
python -m venv venv
.\venv\Scripts\activate
python -m pip install -r requirements.txt
```

Create `.env` in `gym_backend/`:

```env
SECRET_KEY=change-me
DB_NAME=neondb
DB_USER=neondb_owner
DB_PASSWORD=REPLACE_THIS_NOW
DB_HOST=ep-frosty-brook-a2uykdo6-pooler.eu-central-1.aws.neon.tech
DB_PORT=5432
ALLOWED_HOSTS=127.0.0.1,localhost
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
```

Run server (dev settings):

```powershell
set DJANGO_ENV=dev
python manage.py runserver
```

## Settings Structure

- `config/settings/base.py` – shared settings
- `config/settings/dev.py` – dev overrides (DEBUG=True, SQLite fallback)
- `config/settings/prod.py` – prod overrides (DEBUG=False)
- `config/settings/__init__.py` – selects dev/prod via `DJANGO_ENV`

## Key Features

- JWT auth (SimpleJWT)
- Custom login + register endpoints
- Member profiles + weight tracking
- QR token generation + validation for entry
- Admin analytics
- Custom middleware (request id, logging, JWT checks)
- CORS support (auto-disabled if package missing)

## API Endpoints (Main)

Auth:
- `POST /api/auth/register/`
- `POST /api/auth/login/`
- `POST /api/auth/token/` (SimpleJWT)
- `POST /api/auth/token/refresh/`

Member:
- `GET/PUT /api/auth/profile/`
- `GET/POST /api/auth/weights/`
- `DELETE /api/auth/weights/<id>/`
- `GET /api/auth/member/today/`

QR:
- `GET /api/member/qr/`
- `POST /api/qr/validate/`

Admin:
- `GET /api/auth/admin/analytics/`

Health:
- `GET /health/`

## Middleware

Configured in `config/middleware.py` and `config/settings/base.py`:

- `RequestIdMiddleware`: adds `X-Request-Id` header
- `RequestLoggingMiddleware`: logs requests with timing
- `JwtAuthCheckMiddleware`: enforces JWT on `/api/*` (exempt auth endpoints)

## Running Migrations

```powershell
python manage.py makemigrations
python manage.py migrate
```

## Troubleshooting

- **ModuleNotFoundError: corsheaders**  
  Activate venv and install requirements.  
  ```powershell
  .\venv\Scripts\activate
  python -m pip install -r requirements.txt
  ```

- **Database password error**  
  Update `DB_PASSWORD` in `.env` or rely on SQLite fallback in dev.

## Project Structure

```
gym_backend/
  config/
    settings/
  users/
  qr/
  core/
  manage.py
```


khaled : iam here my name is khaled
