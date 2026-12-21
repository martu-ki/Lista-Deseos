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
