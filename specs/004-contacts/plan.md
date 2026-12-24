# 004 · Contactos · Plan técnico

[Índice](../../README.md) · [Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

1. **MySQL** — Aplicar el modelo y sus restricciones a estos datos: relaciones, solicitudes y bloqueos.
2. **Python** — Resolver ambos identificadores a la misma cuenta y verificar cupos al aceptar. Verificar entradas, permisos y errores según OpenAPI.
3. **React** — Buscar por QR o @usuario y gestionar solicitudes. Mostrar estados de carga, confirmación y error.
4. **Verificación** — Ejecutar los casos 004-1 a 004-9 en integración y comprobar que la interfaz refleja la respuesta del servidor.

## Trazabilidad técnica

[Arquitectura](../../docs/architecture/README.md) · [Operaciones 004](../../docs/api/README.md#004) · [OpenAPI](../../docs/api/openapi.json)

**Tablas principales** — account, relation, block, recipient. Consultar el [modelo de datos](../../docs/database/er-model.md) y el [diccionario](../../docs/database/data-dictionary.md).

Vincular cada caso de aceptación con el operationId y la prueba correspondiente. Comprobar la respuesta y los cambios persistidos antes de cerrar la tarea.

## Fase 5

- Reutilizar el par único ordenado y la tabla de bloqueos de la Fase 2. Bloquear ambas cuentas en orden antes de cambiar la relación. Comprobar las dos cuotas bajo el mismo bloqueo y renovar el ID al iniciar otra solicitud tras un estado terminal.
- Usar el UUID aleatorio de la cuenta firmado con un propósito exclusivo para el QR. El identificador no inicia sesión ni concede permisos. Evitar duplicar la identidad en la base.
- La interfaz resuelve un único @usuario o QR y exige una segunda acción para solicitar. Mostrar solicitudes recibidas y enviadas, contactos, listas visibles y bloqueos propios. Procesar las imágenes en el dispositivo.
- Vincular las pruebas de API y React a 004-1 a 004-9. Las preferencias detalladas corresponden al módulo 005.
