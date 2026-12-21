# 001 · Autenticación · Plan técnico

[Índice](../../README.md) · [Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

1. **MySQL** — Aplicar el modelo y sus restricciones a estos datos: cuenta, correo verificado, rol y sesiones.
2. **Python** — Validar estado y credenciales antes del desafío de 008. Verificar entradas, permisos y errores según OpenAPI.
3. **React** — Registro, login y cierre de sesiones. Mostrar estados de carga, confirmación y error.
4. **Verificación** — Ejecutar los casos 001-1 a 001-3 en integración y comprobar que la interfaz refleja la respuesta del servidor.

## Trazabilidad técnica

[Arquitectura](../../docs/architecture/README.md) · [Operaciones 001](../../docs/api/README.md#001) · [OpenAPI](../../docs/api/openapi.json)

**Tablas principales** — account, profile, session, challenge, subscription. Consultar el [modelo de datos](../../docs/database/er-model.md) y el [diccionario](../../docs/database/data-dictionary.md).

Vincular cada caso de aceptación con el operationId y la prueba correspondiente. Comprobar la respuesta y los cambios persistidos antes de cerrar la tarea.

## Implementación de Fase 1

Django gestiona la cookie y la autenticación. [API](../../backend/accounts/api.py) aplica permisos de cuenta y [seguridad](../../backend/accounts/security.py) gestiona los desafíos. Las escrituras del navegador incluyen X-CSRFToken. La tabla account conserva plan FREE hasta desarrollar 006. LoginSession vincula la sesión de Django con su identificador público y su versión. Los errores de acceso se registran sin secretos.

La versión de desarrollo usa límites en memoria por proceso. Antes de ampliar el despliegue se requiere un contador compartido, entrega de alertas con reintentos, auditoría persistente y un procedimiento de identidad para pérdida de todos los medios. El cambio de contraseña se implementa en [002](../002-user-profile/plan.md).
