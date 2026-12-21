# 003 · Listas de deseos · Plan técnico

[Índice](../../README.md) · [Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

1. **MySQL** — Aplicar el modelo y sus restricciones a estos datos: listas, deseos, imágenes y eventos.
2. **Python** — Aplicar cuotas de 006 y comprobar permisos de 004 en cada lectura. Verificar entradas, permisos y errores según OpenAPI.
3. **React** — Alta de deseos con enlaces e imágenes, listas por evento e historial. Mostrar estados de carga, confirmación y error.
4. **Verificación** — Ejecutar los casos 003-1 a 003-4 en integración y comprobar que la interfaz refleja la respuesta del servidor.

## Trazabilidad técnica

[Arquitectura](../../docs/architecture/README.md) · [Operaciones 003](../../docs/api/README.md#003) · [OpenAPI](../../docs/api/openapi.json)

**Tablas principales** — wishlist, wish, image, policy, recipient. Consultar el [modelo de datos](../../docs/database/er-model.md) y el [diccionario](../../docs/database/data-dictionary.md).

Vincular cada caso de aceptación con el operationId y la prueba correspondiente. Comprobar la respuesta y los cambios persistidos antes de cerrar la tarea.
