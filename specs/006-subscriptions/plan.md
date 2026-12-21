# 006 · Planes y suscripciones · Plan técnico

[Índice](../../README.md) · [Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

1. **MySQL** — Aplicar el modelo y sus restricciones a estos datos: plan, estado, período cubierto y pagos.
2. **Python** — Centralizar cuotas y evaluar Mercado Pago mediante un adaptador que descarte confirmaciones duplicadas. Verificar entradas, permisos y errores según OpenAPI.
3. **React** — Portada, contratación, cancelación y beneficios. Mostrar estados de carga, confirmación y error.
4. **Verificación** — Ejecutar los casos 006-1 a 006-5 en integración y comprobar que la interfaz refleja la respuesta del servidor.

## Trazabilidad técnica

[Arquitectura](../../docs/architecture/README.md) · [Operaciones 006](../../docs/api/README.md#006) · [OpenAPI](../../docs/api/openapi.json)

**Tablas principales** — plan, subscription, checkout, payment_event, profile, outbox. Consultar el [modelo de datos](../../docs/database/er-model.md) y el [diccionario](../../docs/database/data-dictionary.md).

Vincular cada caso de aceptación con el operationId y la prueba correspondiente. Comprobar la respuesta y los cambios persistidos antes de cerrar la tarea.
