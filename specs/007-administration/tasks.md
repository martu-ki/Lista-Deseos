# 007 · Administración · Tareas

[Índice](../../README.md) · [Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

- [x] Revisar RF-03, SEG-01 y verificar la cobertura de los contratos de API.
- [x] Modelar y migrar los datos de estados, motivos, actor, recurso y fecha.
- [x] Validar rol y segundo factor antes de consultar datos.
- [x] Implementar en React la siguiente funcionalidad: panel, usuarios, suscripciones, reportes y auditoría.

## Pruebas y evidencias

- [x] 007-1 · CA-02 y RN-11 al acceder como cliente → devolver HTTP 403 sin datos y registrar intento.
- [x] 007-2 · RN-08 al crear administradores fuera del proceso autorizado → denegar.
- [x] 007-3 · RN-09 y RN-10 al suspender → exigir motivo y auditar el cambio.
- [x] 007-4 · RN-12 al consultar usuarios → excluir contraseñas y contenido privado.
- [x] 007-5 · RN-11 al borrar auditoría o elevar el rol propio → denegar.
- [x] Adjuntar resultados por caso y revisar la trazabilidad con los ADR.

- [x] Validar las respuestas y los permisos del módulo [007](../../docs/api/README.md#007) frente a OpenAPI y adjuntar evidencia.
- [x] 007-6 · Verificar TOTP real con un secreto de prueba, sesión y CSRF.
- [x] 007-7 · Suspender y reactivar sin recuperar sesiones.
- [x] 007-8 · Comprobar proyecciones mínimas de cuentas y planes.
- [x] 007-9 · Crear, revisar y cerrar reportes.
- [x] 007-10 · Probar la segunda página y el rechazo de un cursor con filtros distintos.
- [x] 007-11 · Comprobar el rechazo de campos adicionales y la reversión por fallo de auditoría.

## Evidencia reproducible

| Casos | Comprobaciones |
| --- | --- |
| 007-1, 007-5, 007-6 | test_gate_and_immutable_audit y pruebas de acceso React |
| 007-2, 007-6 | test_internal_creation_and_totp y test_client_flow |
| 007-3, 007-7, 007-11 | test_suspend_revoke_and_reactivate y confirmación de cambios en React |
| 007-4, 007-8, 007-10 | test_minimal_users_and_plans y consulta de suscripción |
| 007-9 | test_reports y pruebas de reporte desde Contactos y Administración |

[API y comando interno](../../backend/tests/test_administration.py) · [Registro público](../../backend/tests/test_accounts.py) · [Interfaz](../../frontend/src/Administration.test.tsx) · [Migración](../../backend/accounts/migrations/0006_administration.py)

Desde backend ejecutar pytest sobre MySQL aislado y python -m openapi_spec_validator ../docs/api/openapi.json. Desde frontend ejecutar npm test, npm run lint y npm run build.
