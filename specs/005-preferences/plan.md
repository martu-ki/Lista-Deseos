# 005 · Preferencias · Plan técnico

[Índice](../../README.md) · [Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

1. **MySQL** — Aplicar el modelo y sus restricciones a estos datos: colores, tallas, tipos, estilos y visibilidad.
2. **Python** — Filtrar campos en el servidor según la relación de 004. Verificar entradas, permisos y errores según OpenAPI.
3. **React** — Editar gustos y elegir destinatarios. Mostrar estados de carga, confirmación y error.
4. **Verificación** — Ejecutar los casos 005-1 a 005-9 en integración y comprobar que la interfaz refleja la respuesta del servidor.

## Trazabilidad técnica

[Arquitectura](../../docs/architecture/README.md) · [Operaciones 005](../../docs/api/README.md#005) · [OpenAPI](../../docs/api/openapi.json)

**Tablas principales** — preference, policy, recipient, relation. Consultar el [modelo de datos](../../docs/database/er-model.md) y el [diccionario](../../docs/database/data-dictionary.md).

Vincular cada caso de aceptación con el operationId y la prueba correspondiente. Comprobar la respuesta y los cambios persistidos antes de cerrar la tarea.

## Fase 6 · RN-20

- Cada fila de preference usa una política propia. Se permiten varios valores por categoría y se conserva el orden dentro de cada grupo. Cada alta de talla comienza en PRIVATE y el resto en CONTACTS. La interfaz hace explícita esa elección en el PUT.
- GET propio devuelve key, value y access. PUT sustituye el conjunto dentro de una transacción con bloqueo del titular. Se validan primero los destinatarios contra las relaciones aceptadas. Un error revierte el conjunto. Un arreglo vacío elimina las preferencias.
- GET compartido verifica el vínculo y cada permiso en el momento de la lectura. Solo devuelve key y value. Sin vínculo vigente, devolver 404. Si el vínculo existe pero ningún valor está autorizado, devolver una colección vacía.
- React ofrece un editor en Mi cuenta y una vista de lectura en Contactos. Verificar 005-1 a 005-9 con dos contactos, un tercero, revocación y sustituciones fallidas.
