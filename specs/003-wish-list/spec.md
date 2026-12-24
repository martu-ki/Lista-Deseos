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
| 003-5 | Otra persona conoce el identificador de una lista privada o intenta modificarla | Responder 404 sin exponer sus deseos ni imágenes. |
| 003-6 | El titular comparte una lista y después revoca el acceso o hay un bloqueo | Volver a comprobar permisos al leer la lista, sus deseos y archivos. Ocultar destinatarios a terceros. |
| 003-7 | El titular edita o elimina un deseo o lista | Persistir los cambios y retirar las imágenes tras confirmar el borrado. |
| 003-8 | Un cliente PREMIUM marca un deseo como cumplido dos veces | Mostrarlo una sola vez en su historial. Restringir el historial al titular PREMIUM. |
