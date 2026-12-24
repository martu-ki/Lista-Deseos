# Catálogo REST · /api/v1

[OpenAPI 3.1](openapi.json) · [Errores](error-codes.md) · [Autenticación y permisos](../decisions/ADR-007-api-security.md)

El contrato define las entradas y respuestas. Los módulos se identifican por etiqueta. Los métodos de escritura del navegador requieren X-CSRFToken. El evento firmado de pagos es el contrato interno del adaptador y depende de la selección del proveedor.

## 001

[Plan de 001-authentication](../../specs/001-authentication/plan.md) · 8 operaciones

| Operación | Acceso | Función |
| --- | --- | --- |
| `GET /auth/csrf` | public | Obtener protección CSRF |
| `POST /auth/register` | public | Registrar cliente y enviar verificación |
| `POST /auth/verify-email` | public | Confirmar correo |
| `POST /auth/resend` | public | Reenviar enlace de verificación |
| `POST /auth/login` | public | Validar contraseña e iniciar sesión o desafío |
| `GET /sessions` | auth | Consultar sesiones propias |
| `DELETE /sessions/{sessionId}` | auth | Revocar sesión propia |
| `POST /auth/logout` | auth | Cerrar sesión actual |

## 002

[Plan de 002-user-profile](../../specs/002-user-profile/plan.md) · 10 operaciones

| Operación | Acceso | Función |
| --- | --- | --- |
| `GET /me` | auth | Consultar perfil propio |
| `PUT /me` | auth | Sustituir campos editables |
| `POST /me/password` | auth | Cambiar contraseña y revocar sesiones |
| `GET /users/{userId}` | client | Consultar perfil filtrado |
| `PUT /me/birthday-access` | client | Configurar privacidad del cumpleaños |
| `PUT /me/photo-access` | client | Configurar privacidad de la fotografía |
| `POST /me/photo` | auth | Subir o reemplazar la imagen del titular |
| `DELETE /me/photo` | auth | Quitar la foto propia |
| `GET /users/{userId}/photo` | auth | Leer foto autorizada sin caché |
| `GET /me/audience` | client | Listar destinatarios aceptados y sin bloqueo |

## 003

Las lecturas de listas compartidas omiten los identificadores de destinatarios y comprueban el vínculo y los bloqueos en cada consulta. Los deseos incluyen un arreglo de UUID de imágenes. GET /images/{imageId} exige sesión y devuelve JPEG sin almacenamiento en caché. PUT /wishes/{wishId}/fulfillment es idempotente y no requiere cuerpo.

[Plan de 003-wish-list](../../specs/003-wish-list/plan.md) · 14 operaciones

| Operación | Acceso | Función |
| --- | --- | --- |
| `GET /lists` | client | Consultar listas propias |
| `POST /lists` | client | Crear lista propia |
| `PUT /lists/{listId}` | client | Cambiar lista y destinatarios |
| `DELETE /lists/{listId}` | client | Eliminar lista propia |
| `GET /users/{userId}/lists` | client | Consultar listas visibles |
| `GET /lists/{listId}/wishes` | client | Consultar deseos visibles |
| `POST /lists/{listId}/wishes` | client | Agregar deseo con control de cuota |
| `PUT /wishes/{wishId}` | client | Editar deseo propio |
| `DELETE /wishes/{wishId}` | client | Eliminar deseo propio |
| `PUT /wishes/{wishId}/fulfillment` | premium | Marcar como cumplido |
| `GET /me/history` | premium | Consultar historial |
| `POST /wishes/{wishId}/images` | client | Adjuntar imagen |
| `GET /images/{imageId}` | client | Leer imagen con permiso vigente |
| `DELETE /images/{imageId}` | client | Quitar imagen |

## 004

[Plan de 004-contacts](../../specs/004-contacts/plan.md) · 6 operaciones

| Operación | Acceso | Función |
| --- | --- | --- |
| `GET /me/qr` | client | Obtener identificador para QR |
| `POST /contacts/resolve` | client | Resolver nombre o QR |
| `GET /contacts` | client | Ver relaciones propias |
| `POST /contacts` | client | Enviar solicitud |
| `PATCH /contacts/{relationId}` | client | Aplicar transición autorizada |
| `POST /blocks` | client | Bloquear sin solicitud previa |

La resolución admite exactamente un campo, username o qr_token. Solo devuelve id, username y display_name. El QR tiene el prefijo LD1 y una firma de descubrimiento. El cliente envía user_id para solicitar o bloquear. GET /contacts devuelve relaciones pendientes, aceptadas y bloqueos propios. El campo peer identifica a la otra persona sin exponer datos privados.

PATCH recibe action. ACCEPT y REJECT corresponden al destinatario de una solicitud pendiente. CANCEL corresponde al remitente. REMOVE exige una relación aceptada. BLOCK interrumpe el vínculo y UNBLOCK exige un bloqueo propio. Los estados terminales se ocultan. Una nueva solicitud obtiene otro UUID. Las rutas de contactos requieren sesión de cliente y las escrituras requieren CSRF.

## 005

[Plan de 005-preferences](../../specs/005-preferences/plan.md) · 3 operaciones

| Operación | Acceso | Función |
| --- | --- | --- |
| `GET /me/preferences` | client | Ver preferencias propias |
| `PUT /me/preferences` | client | Sustituir preferencias y visibilidad |
| `GET /users/{userId}/preferences` | client | Consultar preferencias filtradas |

El titular recibe items con key, value y access. PUT recibe directamente un arreglo de esos objetos y devuelve 204. El orden del envío se conserva. Cada valor admite entre 1 y 200 caracteres tras recortar espacios. En la interfaz SIZE empieza en PRIVATE y COLOR, TYPE y STYLE en CONTACTS. El cliente especifica siempre access. SELECTED_CONTACTS exige al menos un UUID de contacto aceptado sin repeticiones. Para las otras opciones se envía recipients vacío.

El envío reemplaza toda la colección de forma atómica. Un arreglo vacío elimina las preferencias. Una entrada inválida devuelve 400 y conserva los valores previos. El cuerpo admite hasta 1 MiB.

GET /users/{userId}/preferences devuelve únicamente key y value visibles. Sin vínculo aceptado, con bloqueo o ante un identificador inexistente responde 404. Si hay vínculo pero ningún valor compartido, devuelve 200 con items vacío. Las colecciones se entregan completas con next_cursor nulo.

## 006

[Plan de 006-subscriptions](../../specs/006-subscriptions/plan.md) · 6 operaciones

| Operación | Acceso | Función |
| --- | --- | --- |
| `GET /plans` | public | Comparar planes |
| `GET /me/subscription` | client | Ver suscripción |
| `POST /checkouts` | client | Solicitar PREMIUM sin activar beneficios |
| `POST /me/subscription/cancel` | client | Anular pedido pendiente o cancelar renovación |
| `POST /payments/events` | signed | Recibir evento del adaptador de pago |
| `PUT /me/options` | premium | Configurar tema y recordatorios |

El período se envía como `MONTH` o `YEAR` en el campo interval con una cabecera Idempotency-Key por intento. Reutilizar la clave con el mismo período recupera la misma operación. El solicitante se obtiene de la sesión y el importe en CLP, del catálogo. No se aceptan precios, estado de pago ni cuentas en el cuerpo.

La Fase 3 entrega un comprobante sin redirección externa. El endpoint firmado de pagos y las opciones avanzadas pertenecen a la Fase 8. [Reglas de cobertura y pruebas](../../specs/006-subscriptions/plan.md).

## 007

[Plan de 007-administration](../../specs/007-administration/plan.md) · 10 operaciones

| Operación | Acceso | Función |
| --- | --- | --- |
| `POST /reports` | client | Reportar una cuenta |
| `GET /admin/session` | admin | Comprobar rol y segundo factor |
| `GET /admin/stats` | admin | Consultar estadísticas |
| `GET /admin/users` | admin | Listar cuentas |
| `POST /admin/users/{userId}/suspend` | admin | Suspender y revocar sesiones |
| `POST /admin/users/{userId}/reactivate` | admin | Reactivar cuenta |
| `GET /admin/users/{userId}/subscription` | admin | Consultar estado del plan |
| `GET /admin/reports` | admin | Consultar reportes |
| `PATCH /admin/reports/{reportId}` | admin | Gestionar reporte |
| `GET /admin/audit` | admin | Consultar auditoría |

El panel exige sesión administrativa con segundo factor en cada operación y CSRF en las escrituras. GET /admin/users admite q para buscar una parte del nombre de usuario o el UUID y state para ACTIVE, SUSPENDED o PENDING. Las colecciones se ordenan por fecha e ID descendentes en páginas de 25. El cursor firmado queda vinculado a la ruta y los filtros.

El directorio expone solo id, username y state. Las suscripciones exponen plan, estado e intervalo y fecha de cobertura cuando existen. Los indicadores cuentan clientes, coberturas PREMIUM vigentes incluso tras una cancelación anticipada y reportes OPEN o REVIEWING.

Suspender exige un objeto con reason de 1 a 500 caracteres. Reactivar admite un objeto vacío. Las dos operaciones devuelven 204. El registro de auditoría incluye el motivo de la suspensión. Para reportar se envían user_id y reason. Solo la administración puede pasar un reporte a REVIEWING o CLOSED. El cierre es definitivo y no suspende automáticamente al usuario.

## 008

[Plan de 008-security](../../specs/008-security/plan.md) · 7 operaciones

| Operación | Acceso | Función |
| --- | --- | --- |
| `POST /auth/totp/verify` | public | Completar desafío TOTP |
| `POST /auth/totp/enroll` | public | Preparar TOTP con desafío de alta |
| `POST /auth/totp/confirm` | public | Confirmar alta y entregar diez códigos una sola vez |
| `POST /auth/recover` | public | Consumir código y exigir nuevo enrolamiento |
| `POST /me/totp/start` | auth | Reautenticar titular para activar TOTP |
| `POST /me/totp/disable` | client | Desactivar con desafío de reautenticación y TOTP |
| `POST /me/reauth` | auth | Crear desafío de reautenticación del titular |
