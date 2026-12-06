#!/usr/bin/env bash
set -euo pipefail
python manage.py migrate --noinput
if [ "${SEED_DEMO:-false}" = "true" ]; then python manage.py crear_demo; fi
exec gunicorn sistema_escolar_backend.wsgi:application --bind "0.0.0.0:${PORT:-8000}" --workers 2 --timeout 120
