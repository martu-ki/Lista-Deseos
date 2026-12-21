# Arquitectura prevista

[Índice SDD](../../README.md)

React presenta los datos autorizados. El backend Python identifica al usuario y valida rol, titularidad, vínculo, visibilidad y plan según la operación. MySQL persiste las relaciones y el estado del dominio.

## Flujos entre módulos

- **Acceso** — 001 valida credenciales y estado. 008 verifica el segundo factor cuando corresponde. 007 exige además el rol administrativo y registra acciones.
- **Consulta compartida** — 004 comprueba el vínculo actual. 003 y 005 aplican la visibilidad de cada recurso. 002 limita los campos del perfil.
- **Suscripción** — 006 confirma el pago y determina la cobertura. 003 y 004 comprueban cuotas al guardar para evitar excederlas con solicitudes simultáneas.

Las decisiones de diseño se documentan en [ADR-001](../../docs/decisions/ADR-001-pricing.md) · [ADR-002](../../docs/decisions/ADR-002-roles.md) · [ADR-003](../../docs/decisions/ADR-003-privacy.md) · [ADR-004](../../docs/decisions/ADR-004-authentication.md).
