# 006 · Planes y suscripciones · Tareas

[Índice](../../README.md) · [Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

## Fase 3 · ADR-001 y RN-01 a RN-06

- [x] 006-1 y 006-2 · Registro GRATIS, seguridad y catálogo. Ver test_catalog_and_registration y pruebas de portada.
- [x] 006-3 y 006-9 · Pedido y pago idempotente. Ver test_pending_and_receipt y test_confirm_once.
- [x] 006-4 y 006-10 · Cancelación, vencimiento y recuperación. Ver test_cancel_and_downgrade y test_demo_command_and_renewal.
- [x] 006-5 y 006-8 · Permisos por plan y cuotas de imágenes. Ver test_scope_and_images y catálogo.
- [x] 006-6 y 006-7 · Concurrencia, listas y contactos. Ver test_last_slot_concurrent y test_contact_limits_on_both_sides.
- [x] 006-11 · Anulación y restricciones por rol. Ver test_pending_and_receipt y pruebas de Mi plan.

## Evidencia reproducible

En backend ejecutar `pytest tests/test_subscriptions.py` contra MySQL de pruebas y `python -m openapi_spec_validator ../docs/api/openapi.json`. En frontend ejecutar `npx vitest run`. Pasaron las suites completas de Django (22) y React (10) y la validación del contrato.

[Pruebas de dominio](../../backend/tests/test_subscriptions.py) · [Pruebas de interfaz](../../frontend/src/Plans.test.tsx) · [Operaciones](../../docs/api/README.md#006)

## Fases posteriores

- [ ] Integrar Mercado Pago y validar notificaciones reales antes de confirmar pagos.
- [ ] Implementar las funciones avanzadas de PREMIUM según los permisos del catálogo.
