# 002 · Perfil personal · Plan técnico

[Índice](../../README.md) · [Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

1. **MySQL** — Aplicar el modelo y sus restricciones a estos datos: titular, foto y cumpleaños.
2. **Python** — Separar campos públicos y privados y comprobar titularidad. Verificar entradas, permisos y errores según OpenAPI.
3. **React** — Editar perfil y contraseña. Mostrar estados de carga, confirmación y error.
4. **Verificación** — Ejecutar los casos 002-1 a 002-3 en integración y comprobar que la interfaz refleja la respuesta del servidor.

## Trazabilidad técnica

[Arquitectura](../../docs/architecture/README.md) · [Operaciones 002](../../docs/api/README.md#002) · [OpenAPI](../../docs/api/openapi.json)

**Tablas principales** — account, profile, policy, recipient. Consultar el [modelo de datos](../../docs/database/er-model.md) y el [diccionario](../../docs/database/data-dictionary.md).

Vincular cada caso de aceptación con el operationId y la prueba correspondiente. Comprobar la respuesta y los cambios persistidos antes de cerrar la tarea.
