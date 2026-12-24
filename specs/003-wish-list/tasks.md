# 003 · Listas de deseos · Tareas

[Índice](../../README.md) · [Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

- [x] Revisar RF-06 y verificar la cobertura de los contratos de API.
- [x] Modelar y migrar los datos de listas, deseos, imágenes y eventos.
- [x] Aplicar cuotas de 006 y comprobar permisos de contacto con ADR-003 en cada lectura.
- [x] Implementar en React la siguiente funcionalidad: alta de deseos con enlaces e imágenes, listas por evento e historial.

## Pruebas y evidencias

- [x] 003-1 · CA-01 con 20 deseos GRATIS al añadir otro → conservar los 20, informar del límite y ofrecer PREMIUM.
- [x] 003-2 · RF-06 al guardar Auriculares con enlace → recuperar ambos al recargar.
- [x] 003-3 · D-01 al superar una imagen en GRATIS o cinco en PREMIUM → rechazar la adicional.
- [x] 003-4 · D-01 al crear una segunda lista por evento → permitir en PREMIUM y denegar en GRATIS.
- [x] Adjuntar resultados por caso y revisar la trazabilidad con los ADR.

- [x] Validar las respuestas y los permisos del módulo [003](../../docs/api/README.md#003) frente a OpenAPI y adjuntar evidencia.
- [x] 003-5 a 003-7 · Verificar edición, privacidad, bloqueo y borrado en cascada.
- [x] 003-8 · Verificar cumplimiento idempotente e historial del titular.

## Evidencias reproducibles

| Casos | Pruebas |
| --- | --- |
| 003-1 a 003-4 | [Interfaz](../../frontend/src/Lists.test.tsx) y [cuotas](../../backend/tests/test_subscriptions.py) |
| 003-2 y 003-5 a 003-7 | [test_lists_and_files](../../backend/tests/test_wishes.py) |
| 003-4 y 003-8 | [test_history_and_events](../../backend/tests/test_wishes.py) |

Ejecutar pytest en backend contra una base de pruebas MySQL y npm test en frontend. Validar el documento con python -m openapi_spec_validator docs/api/openapi.json desde la raíz. El validador comprueba la estructura del contrato. Los casos de integración comprueban estados HTTP, contenido y permisos.
