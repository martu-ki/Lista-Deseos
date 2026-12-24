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

## Fase 4

La pantalla Mis listas consume 003. Toda lista nueva usa CONTACTS por defecto según ADR-003, con opción de cambiarlo al crear o editar. Centralizar la lectura de permisos con el perfil. Bloquear la cuenta para modificar recursos y retirar archivos después del commit. Los cumplidos siguen contando en la cuota y el historial refleja los deseos cumplidos que todavía existen.

Verificar 003-1 a 003-8 con MySQL aislado, React y los contratos de OpenAPI.
