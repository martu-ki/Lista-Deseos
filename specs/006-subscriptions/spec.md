# 006 · Planes y suscripciones

[Índice](../../README.md) · [Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

## Alcance

Fase 3. Comparar planes, solicitar PREMIUM, consultar cobertura, cancelar y aplicar cuotas en las escrituras. La pasarela, el cobro real y las pantallas de beneficios avanzados se integran en Fase 8. Solo el servidor decide el precio y el plan efectivo.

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
| 006-6 | Dos solicitudes simultáneas con 19 deseos GRATIS | Solo una crea el vigésimo. La otra recibe WISH_LIMIT_REACHED y HTTP 409. |
| 006-7 | Se intenta superar 1 lista, 15 contactos o 1 imagen en GRATIS | Rechazar solo la incorporación que exceda el cupo. Comprobar a ambos participantes al aceptar. |
| 006-8 | PREMIUM con cinco imágenes en un deseo | Rechazar la sexta sin impedir adjuntar imágenes a otro deseo. |
| 006-9 | Dos confirmaciones iguales o un importe, moneda o titular incorrectos | Acreditar el pago válido una sola vez. Nunca activar desde datos enviados por el navegador. |
| 006-10 | Llega el fin de cobertura o una renovación atrasada | Sin período pagado vigente aplicar GRATIS y conservar datos. Una confirmación válida permite recuperar PREMIUM. |
| 006-11 | Cliente con pedido pendiente o administrador | El primero puede anularlo sin cargo. El administrador no tiene suscripción ni puede contratar. |
