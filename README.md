# Warehouse Management API

Django REST Framework API for the IIT Bombay warehouse assessment. It supplies persistent SQLite-backed authentication, permissions, warehouse workflows, shuttle data, audit data, and seven days of occupancy snapshots.

## Supported runtime

Python 3.9+ (tested with Python 3.9). SQLite is the local/evaluation datastore and is selected with `SQLITE_PATH`.

## Local setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # then set distinct local disposable EVAL_* passwords
set -a; source .env; set +a
python manage.py migrate --noinput
python manage.py seed_demo
python manage.py runserver 127.0.0.1:8000 --noreload
```

`seed_demo` is idempotent: it updates the three named demo accounts, the warehouse records, one shuttle, and the seven required snapshots. It does not delete non-demo accounts, pallets, or events. It requires all six `EVAL_*` environment variables and never provides a public fallback password.

## Key routes

`GET /health/` is unauthenticated readiness. Other routes are under 
`/api/`, including 
`auth/login/`, `warehouse/`,
`operations/load/`,
`operations/unload/`,
`shuttle/`, `dashboard/`
, and `users/`.

The UI repository documents the integrated application and links to the complete design notes. For deployment, set a unique `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=false`, a persistent database path/provider, `DJANGO_ALLOWED_HOSTS`, and the hosted UI in `CORS_ALLOWED_ORIGINS`.

## Render deployment

`render.yaml` provisions a free web service and free managed PostgreSQL database. On Render, `DATABASE_URL` selects PostgreSQL while `SQLITE_PATH` continues to select SQLite locally. The Blueprint asks for the three hosted demo usernames and distinct 12–128 character passwords, and for the hosted UI URL as `CORS_ALLOWED_ORIGINS`; these secrets are never committed. Its build command migrates and seeds the database, and `/health/` is the readiness path.

The free service can cold-start after idle time. Render's free PostgreSQL database expires after 30 days, so this configuration is intended to meet the assessment's 14-day demonstration period, not to provide long-term production retention.
