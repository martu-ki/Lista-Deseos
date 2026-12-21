# 004 · Contactos

[Índice](../../README.md) · [Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

## Alcance

Buscar por QR o @usuario y gestionar solicitudes.

**Requisitos** — RF-08, RF-09, RF-10, SEG-02

**Decisiones** — [ADR-001](../../docs/decisions/ADR-001-pricing.md) · [ADR-003](../../docs/decisions/ADR-003-privacy.md)

## Criterios de aceptación

| Caso | Referencia y condición | Resultado esperado |
| --- | --- | --- |
| 004-1 | CA-03 y RN-17 a RN-18 al eliminar a Natalia | impedir inmediatamente que lea la lista de Martina por el enlace anterior |
| 004-2 | RN-13 y RN-16 al escanear un QR | identificar la cuenta sin conceder acceso hasta aceptar |
| 004-3 | RN-14 y RN-15 al solicitar amistad propia o duplicada | no crear vínculo |
| 004-4 | RN-19 durante un bloqueo | rechazar solicitudes del bloqueado |
| 004-5 | D-01 con 15 contactos GRATIS | impedir aceptar otro |
