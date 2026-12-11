# Showcase — Django gallery app with REST API

[![CI](https://github.com/mruthul/django-project/actions/workflows/ci.yml/badge.svg)](https://github.com/mruthul/django-project/actions/workflows/ci.yml)

A small but production-style Django 5.2 project: users sign up, upload items
(name, brand, year, description, photo) and browse a public gallery with search,
filters and pagination. The same data is available through a token-authenticated
REST API built with Django REST Framework.

![Gallery](docs/screenshots/gallery.png)

## Features

- **Accounts** — Django's built-in user model with hashed passwords and password
  validators, sign up (unique email), log in / log out, profile and password change.
- **Gallery** — public list with search, brand and year filters and pagination;
  item detail; draft items visible only to their owner.
- **Ownership rules** — only signed-in users can add items, and only the owner can
  edit or delete an item (enforced in both the web views and the API).
- **Safe uploads** — image type and size validation, random file names stored in a
  per-user folder, files removed when an item is deleted.
- **REST API** — `/api/items/` with list, detail, create, update and delete;
  filtering (`?brand=`, `?year=`), search (`?search=`), ordering (`?ordering=-year`),
  pagination, token authentication and rate limiting.
- **Configuration from the environment** — secret key, debug, hosts and database URL
  come from environment variables (`.env` locally); SQLite by default, PostgreSQL via
  `DATABASE_URL`.
- **Production settings** — secure cookies, HTTPS redirect, HSTS, WhiteNoise static
  files, Gunicorn, non-root Docker image.
- **Quality** — 21 automated tests (models, views, permissions, API, accounts),
  95% coverage, Ruff linting, and GitHub Actions CI running against PostgreSQL.

## Tech stack

Python 3.12 · Django 5.2 LTS · Django REST Framework · django-filter · PostgreSQL /
SQLite · Bootstrap 5 · Gunicorn · WhiteNoise · Docker · GitHub Actions · Ruff

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env               # then set DJANGO_SECRET_KEY
python manage.py migrate
python manage.py seed_demo         # optional: demo user + 8 sample items
python manage.py runserver
```

Open http://127.0.0.1:8000 and log in with `demo` / `demo-pass-123`
(or create your own account). Admin: `python manage.py createsuperuser`, then `/admin/`.

## Run with Docker (PostgreSQL)

```bash
docker compose up --build
docker compose exec web python manage.py seed_demo
```

The app runs on http://localhost:8000 with a PostgreSQL 16 database.

## REST API

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| POST | `/api/auth/token/` | — | Get a token (`username`, `password`) |
| GET | `/api/items/` | optional | List published items (plus your own drafts when signed in) |
| GET | `/api/items/{id}/` | optional | Item detail |
| POST | `/api/items/` | required | Create an item (multipart, with `image`) |
| PATCH / PUT | `/api/items/{id}/` | owner | Update an item |
| DELETE | `/api/items/{id}/` | owner | Delete an item |

```bash
TOKEN=$(curl -s -X POST localhost:8000/api/auth/token/ -d username=demo -d password=demo-pass-123 | python -c "import sys,json;print(json.load(sys.stdin)['token'])")
curl "localhost:8000/api/items/?brand=Tesla&ordering=-year"
curl -H "Authorization: Token $TOKEN" -F name="Hatchback" -F brand=Suzuki -F year=2024 -F image=@photo.jpg localhost:8000/api/items/
```

## Tests and linting

```bash
coverage run manage.py test && coverage report
ruff check . && ruff format --check .
```

## Project structure

```
config/      settings, URLs, WSGI/ASGI
accounts/    sign up, profile, password change (+ tests)
gallery/     Item model, views, forms, validators, admin, seed_demo command
gallery/api/ DRF serializers, permissions, viewset and router
templates/   Bootstrap 5 templates
```

## Screenshots

| Item detail (owner view) | Form validation |
|---|---|
| ![Detail](docs/screenshots/item-detail.png) | ![Validation](docs/screenshots/form-validation.png) |
