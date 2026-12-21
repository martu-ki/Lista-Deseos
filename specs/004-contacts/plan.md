# 004 · Contactos · Plan técnico

[Índice](../../README.md) · [Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

1. **MySQL** — Aplicar el modelo y sus restricciones a estos datos: relaciones, solicitudes y bloqueos.
2. **Python** — Resolver ambos identificadores a la misma cuenta y verificar cupos al aceptar. Verificar entradas, permisos y errores según OpenAPI.
3. **React** — Buscar por QR o @usuario y gestionar solicitudes. Mostrar estados de carga, confirmación y error.
4. **Verificación** — Ejecutar los casos 004-1 a 004-5 en integración y comprobar que la interfaz refleja la respuesta del servidor.

## Trazabilidad técnica

[Arquitectura](../../docs/architecture/README.md) · [Operaciones 004](../../docs/api/README.md#004) · [OpenAPI](../../docs/api/openapi.json)

**Tablas principales** — account, relation, block, recipient. Consultar el [modelo de datos](../../docs/database/er-model.md) y el [diccionario](../../docs/database/data-dictionary.md).

Vincular cada caso de aceptación con el operationId y la prueba correspondiente. Comprobar la respuesta y los cambios persistidos antes de cerrar la tarea.
