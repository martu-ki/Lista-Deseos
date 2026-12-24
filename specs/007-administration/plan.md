# 007 · Administración · Plan técnico

[Índice](../../README.md) · [Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

1. **MySQL** — Aplicar el modelo y sus restricciones a estos datos: estados, motivos, actor, recurso y fecha.
2. **Python** — Validar rol y segundo factor antes de consultar datos. Verificar entradas, permisos y errores según OpenAPI.
3. **React** — Panel, usuarios, suscripciones, reportes y auditoría. Mostrar estados de carga, confirmación y error.
4. **Verificación** — Ejecutar los casos 007-1 a 007-11 en integración y comprobar que la interfaz refleja la respuesta del servidor.

## Trazabilidad técnica

[Arquitectura](../../docs/architecture/README.md) · [Operaciones 007](../../docs/api/README.md#007) · [OpenAPI](../../docs/api/openapi.json)

**Tablas principales** — account, session, report, audit, subscription. Consultar el [modelo de datos](../../docs/database/er-model.md) y el [diccionario](../../docs/database/data-dictionary.md).

Vincular cada caso de aceptación con el operationId y la prueba correspondiente. Comprobar la respuesta y los cambios persistidos antes de cerrar la tarea.

## Fase 7

- Comprobar sesión, rol ADMIN y segundo factor en el servidor antes de devolver información o procesar cambios. Mantener la creación administrativa en el comando interno. El panel gestiona solo clientes.
- Reutilizar is_active y verified_at para distinguir SUSPENDED, ACTIVE y PENDING. Bloquear la cuenta, invalidar sesiones y desafíos y registrar el motivo en la misma transacción. Conservar correo y plan al reactivar.
- Crear report y audit. El cliente aporta el motivo del reporte. El administrador pasa de OPEN a REVIEWING o CLOSED, y de REVIEWING a CLOSED. La auditoría no tiene rutas de edición ni eliminación. Las respuestas administrativas usan campos permitidos explícitamente.
- Probar 007-1 a 007-11 en MySQL aislado. Verificar en React el acceso, la confirmación, los errores, el filtrado y las transiciones antes de publicar.
