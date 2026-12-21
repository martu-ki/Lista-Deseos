# 003 · Listas de deseos

[Índice](../../README.md) · [Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

## Alcance

Alta de deseos con enlaces e imágenes, listas por evento e historial.

**Requisitos** — RF-06

**Decisiones** — [ADR-001](../../docs/decisions/ADR-001-pricing.md) · [ADR-003](../../docs/decisions/ADR-003-privacy.md)

## Criterios de aceptación

| Caso | Referencia y condición | Resultado esperado |
| --- | --- | --- |
| 003-1 | CA-01 con 20 deseos GRATIS al añadir otro | conservar los 20, informar del límite y ofrecer PREMIUM |
| 003-2 | RF-06 al guardar Auriculares con enlace | recuperar ambos al recargar |
| 003-3 | D-01 al superar una imagen en GRATIS o cinco en PREMIUM | rechazar la adicional |
| 003-4 | D-01 al crear una segunda lista por evento | permitir en PREMIUM y denegar en GRATIS |
