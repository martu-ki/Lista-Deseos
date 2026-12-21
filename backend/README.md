# Django · Fase 2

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

La primera migración reserva accounts.Account con UUID binario antes de desarrollar el registro. La migración 0002 añade correo verificado, rol, plan inicial, sesiones, desafíos, TOTP y códigos de recuperación. La prueba de cuentas requiere una base MySQL de pruebas separada y permisos para crear y eliminar únicamente test_lista_deseos. En Compose consulta el paso de permisos del flujo CI. Las pruebas unitarias simulan el cursor para aislar los fallos. La integración usa MySQL desde tests/smoke.sh. Tras modificar pyproject.toml ejecutar uv lock en backend y versionar uv.lock.


La [Fase 2](../specs/002-user-profile/plan.md) añade perfil, fotografía, privacidad y cambio de contraseña.
