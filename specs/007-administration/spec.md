# 007 · Administración

[Índice](../../README.md) · [Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

## Alcance

Panel, usuarios, suscripciones, reportes y auditoría.

**Requisitos** — RF-03, SEG-01

**Decisiones** — [ADR-002](../../docs/decisions/ADR-002-roles.md) · [ADR-004](../../docs/decisions/ADR-004-authentication.md)

## Criterios de aceptación

| Caso | Referencia y condición | Resultado esperado |
| --- | --- | --- |
| 007-1 | CA-02 y RN-11 al acceder como cliente | devolver HTTP 403 sin datos y registrar intento |
| 007-2 | RN-08 al crear administradores fuera del proceso autorizado | denegar |
| 007-3 | RN-09 y RN-10 al suspender | exigir motivo y auditar el cambio |
| 007-4 | RN-12 al consultar usuarios | excluir contraseñas y contenido privado |
| 007-5 | RN-11 al borrar auditoría o elevar el rol propio | denegar |
| 007-6 | RN-21 sin sesión completa, TOTP o CSRF | Denegar la operación. Registrar los intentos administrativos rechazados sin guardar credenciales. |
| 007-7 | RN-09 al suspender o reactivar | Revocar sesiones y desafíos al suspender. Reactivar sin recuperar sesiones, sin verificar correos pendientes ni modificar el plan. |
| 007-8 | RN-12 al consultar estadísticas y suscripciones | Mostrar totales y cobertura sin datos de facturación o uso privado. |
| 007-9 | Un cliente reporta otra cuenta | Requerir motivo y limitar la gestión al administrador. Auditar revisión y cierre sin permitir reapertura. |
| 007-10 | Una búsqueda supera 25 resultados o se intenta reutilizar el cursor con otro filtro | Paginar sin duplicados y rechazar cursores inválidos. |
| 007-11 | Se intenta suspender a otro administrador o modificar atributos ajenos a la operación | Denegar sin cambios. Si falla la auditoría, revertir la modificación. |
