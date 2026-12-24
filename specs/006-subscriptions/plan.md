# 006 · Planes y suscripciones · Plan técnico

[Índice](../../README.md) · [Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

1. MySQL mantiene una suscripción por cliente y fija el precio del catálogo en cada pedido. El plan inicial solo registra el alta.
2. Django bloquea la cuenta durante el recuento y el alta. Al aceptar contactos bloquea ambas cuentas en orden estable. Usar save y los servicios de dominio, evitando escrituras masivas que omiten los controles.
3. React consulta el catálogo y Mi plan. Django verifica titular, importe, moneda y unicidad del pago. Cancelar conserva el período cubierto. Al vencer se aplica GRATIS incluso en mora, sin borrar contenido.
4. Verificar 006-1 a 006-11 según [tareas](tasks.md). Mercado Pago y las interfaces de gestión de recursos pertenecen a fases posteriores.

## Trazabilidad técnica

[Arquitectura](../../docs/architecture/README.md) · [Operaciones 006](../../docs/api/README.md#006) · [OpenAPI](../../docs/api/openapi.json)

**Tablas principales** — plan, subscription, checkout, payment_event, profile, outbox. Consultar el [modelo de datos](../../docs/database/er-model.md) y el [diccionario](../../docs/database/data-dictionary.md).

Vincular cada caso de aceptación con el operationId y la prueba correspondiente. Comprobar la respuesta y los cambios persistidos antes de cerrar la tarea.
