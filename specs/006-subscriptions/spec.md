# 006 · Planes y suscripciones

[Índice](../../README.md) · [Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

## Alcance

Portada, contratación, cancelación y beneficios.

**Requisitos** — RF-01, RF-06

**Decisiones** — [ADR-001](../../docs/decisions/ADR-001-pricing.md)

## Criterios de aceptación

| Caso | Referencia y condición | Resultado esperado |
| --- | --- | --- |
| 006-1 | RN-01 y RN-06 al registrarse | iniciar en GRATIS con seguridad completa |
| 006-2 | RF-01 al abrir la portada | mostrar servicio, precios, registro e inicio de sesión |
| 006-3 | RN-02 y RN-03 al contratar | activar PREMIUM solo al confirmar pago |
| 006-4 | RN-04 y RN-05 al cancelar con 30 deseos | mantener beneficios hasta vencer, conservar los 30 y bloquear altas por encima del límite |
| 006-5 | D-01 al activar PREMIUM | habilitar personalización, recordatorios, eventos e historial |
