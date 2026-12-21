# 008 · Seguridad y recuperación · Plan técnico

[Índice](../../README.md) · [Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

1. **MySQL** — Aplicar el modelo y sus restricciones a estos datos: secretos, hashes, intentos y eventos.
2. **Python** — Integrar con 001 y precisar umbrales y verificación reforzada antes de implementar. Verificar entradas, permisos y errores según OpenAPI.
3. **React** — Activación TOTP, recuperación y alertas. Mostrar estados de carga, confirmación y error.
4. **Verificación** — Ejecutar los casos 008-1 a 008-5 en integración y comprobar que la interfaz refleja la respuesta del servidor.

## Trazabilidad técnica

[Arquitectura](../../docs/architecture/README.md) · [Operaciones 008](../../docs/api/README.md#008) · [OpenAPI](../../docs/api/openapi.json)

**Tablas principales** — account, session, challenge, totp, recovery_code, audit, outbox. Consultar el [modelo de datos](../../docs/database/er-model.md) y el [diccionario](../../docs/database/data-dictionary.md).

Vincular cada caso de aceptación con el operationId y la prueba correspondiente. Comprobar la respuesta y los cambios persistidos antes de cerrar la tarea.

## Implementación de Fase 1

Django gestiona la cookie y la autenticación. [API](../../backend/accounts/api.py) aplica permisos de cuenta y [seguridad](../../backend/accounts/security.py) gestiona los desafíos. Las escrituras del navegador incluyen X-CSRFToken. La tabla account conserva plan FREE hasta desarrollar 006. LoginSession vincula la sesión de Django con su identificador público y su versión. Los errores de acceso se registran sin secretos.

La versión de desarrollo usa límites en memoria por proceso. Antes de ampliar el despliegue se requiere un contador compartido, entrega de alertas con reintentos, auditoría persistente y un procedimiento de identidad para pérdida de todos los medios. El cambio de contraseña se implementa en [002](../002-user-profile/plan.md).
