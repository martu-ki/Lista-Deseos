# 005 · Preferencias · Plan técnico

[Índice](../../README.md) · [Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

1. **MySQL** — Aplicar el modelo y sus restricciones a estos datos: colores, tallas, tipos, estilos y visibilidad.
2. **Python** — Filtrar campos en el servidor según la relación de 004. Verificar entradas, permisos y errores según OpenAPI.
3. **React** — Editar gustos y elegir destinatarios. Mostrar estados de carga, confirmación y error.
4. **Verificación** — Ejecutar los casos 005-1 a 005-4 en integración y comprobar que la interfaz refleja la respuesta del servidor.

## Trazabilidad técnica

[Arquitectura](../../docs/architecture/README.md) · [Operaciones 005](../../docs/api/README.md#005) · [OpenAPI](../../docs/api/openapi.json)

**Tablas principales** — preference, policy, recipient, relation. Consultar el [modelo de datos](../../docs/database/er-model.md) y el [diccionario](../../docs/database/data-dictionary.md).

Vincular cada caso de aceptación con el operationId y la prueba correspondiente. Comprobar la respuesta y los cambios persistidos antes de cerrar la tarea.
