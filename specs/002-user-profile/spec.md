# 002 · Perfil personal

[Índice](../../README.md) · [Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

## Alcance

Editar perfil y contraseña.

**Requisitos** — RF-04, RF-05, SEG-01

**Decisiones** — [ADR-002](../../docs/decisions/ADR-002-roles.md) · [ADR-003](../../docs/decisions/ADR-003-privacy.md) · [ADR-004](../../docs/decisions/ADR-004-authentication.md)

## Criterios de aceptación

| Caso | Referencia y condición | Resultado esperado |
| --- | --- | --- |
| 002-1 | RF-04 al guardar y recargar | mostrar los cambios al titular |
| 002-2 | SEG-01 al intentar editar un perfil ajeno | rechazar sin modificar datos |
| 002-3 | RF-05 y RN-27 tras cambiar la contraseña | enviar alerta y aceptar solo la nueva |
