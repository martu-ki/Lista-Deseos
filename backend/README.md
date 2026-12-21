# Django · Fase 0

[Arranque con Compose](../README.md) · [Arquitectura](../docs/architecture/README.md)

Python 3.13, Django 5.2, DRF y MySQL 8.4. Ejecutar desde la raíz.

```sh
docker compose exec backend python manage.py check
docker compose exec backend python manage.py makemigrations --check --dry-run
docker compose exec backend python manage.py migrate --check
docker compose exec backend pytest -q
docker compose exec backend ruff check
docker compose exec backend ruff format --check
docker compose exec backend python -m openapi_spec_validator /contracts/openapi.json
```

La primera migración reserva accounts.Account con UUID binario antes de desarrollar el registro. Los campos de negocio y permisos se implementarán según 001 y 008. Las pruebas unitarias simulan el cursor para aislar los fallos. La integración usa MySQL desde tests/smoke.sh. Tras modificar pyproject.toml ejecutar uv lock en backend y versionar uv.lock.
