# 002 · Perfil personal · Plan técnico

[Índice](../../README.md) · [Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

1. **MySQL** — Aplicar el modelo y sus restricciones a estos datos: titular, foto y cumpleaños.
2. **Python** — Separar campos públicos y privados y comprobar titularidad. Verificar entradas, permisos y errores según OpenAPI.
3. **React** — Editar perfil y contraseña. Mostrar estados de carga, confirmación y error.
4. **Verificación** — Ejecutar los casos 002-1 a 002-8 en integración y comprobar que la interfaz refleja la respuesta del servidor.

## Trazabilidad técnica

[Arquitectura](../../docs/architecture/README.md) · [Operaciones 002](../../docs/api/README.md#002) · [OpenAPI](../../docs/api/openapi.json)

**Tablas principales** — account, profile, policy, recipient. Consultar el [modelo de datos](../../docs/database/er-model.md) y el [diccionario](../../docs/database/data-dictionary.md).

Vincular cada caso de aceptación con el operationId y la prueba correspondiente. Comprobar la respuesta y los cambios persistidos antes de cerrar la tarea.

## Implementación

- La migración 0003 introduce profile, policy, recipient, relation y block. Las cuentas anteriores reciben valores por defecto al leer y se crea su perfil en la primera escritura. Gestionar vínculos en 004 mediante save() para retirar permisos seleccionados al perder la relación.
- [Servicio](../../backend/accounts/profiles.py). La sesión determina el titular. Cada escritura bloquea su cuenta y revalida su versión. El PUT de texto omite campos opcionales para borrarlos. El correo, rol y plan no forman parte de este formulario.
- La carga multipart reemplaza el campo de URL externa del contrato inicial. Pillow valida el contenido y la orientación, recorta al centro y genera un JPEG de 512 × 512 sin metadatos. La ruta protegida devuelve 404 al perder visibilidad. Se elimina la imagen anterior al confirmar la transacción.
- En la [interfaz](../../frontend/src/Profile.tsx), fotografía y datos tienen guardado independiente. La visibilidad SELECTED_CONTACTS requiere al menos un contacto aceptado y sin bloqueo. Si desaparece el último seleccionado se informa PRIVATE. La gestión de contactos pertenece a 004.
- El cambio de contraseña limita los intentos a cinco en cinco minutos por cuenta. Requiere la clave vigente, aplica los validadores de Django y Argon2id, y revoca los accesos antes de notificar. El correo sigue el mecanismo de 001, con entrega local por defecto.
