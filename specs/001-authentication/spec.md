# 001 · Autenticación

[Índice](../../README.md) · [Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

## Alcance

Registro, login y cierre de sesiones.

**Requisitos** — RF-02, RF-03, RF-11, SEG-03, SEG-04

**Decisiones** — [ADR-002](../../docs/decisions/ADR-002-roles.md) · [ADR-004](../../docs/decisions/ADR-004-authentication.md)

## Criterios de aceptación

| Caso | Referencia y condición | Resultado esperado |
| --- | --- | --- |
| 001-1 | RN-07 cuando se pide rol administrador en el registro público | solo puede crearse un cliente GRATIS |
| 001-2 | RF-03 con correo sin verificar o cuenta suspendida | denegar acceso protegido |
| 001-3 | SEG-04 al reutilizar una sesión cerrada | denegar la consulta del perfil |
