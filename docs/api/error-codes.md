# Errores de la API

[Contrato](openapi.json) · [Sesiones y permisos](../decisions/ADR-007-api-security.md)

HTTP 200 con representación, 201 al crear recursos indicados, 204 sin cuerpo. 400 por validación, 401 por sesión ausente, 403 por permiso o CSRF, 404 para ocultar recursos privados, 409 por cuota o transición, 429 por frecuencia. Errores con code estable, message legible y request_id. Ejemplo CA-01 para POST /lists/{listId}/wishes con cuerpo {"title":"Auriculares"} y veinte deseos ya creados:

```json
{"code":"WISH_LIMIT_REACHED","message":"Alcanzaste los 20 deseos de GRATIS. Puedes ampliar tu plan a PREMIUM.","request_id":"7ad89e71-83bb-4a93-b526-883ef09eaf09"}
```

## Cuotas y suscripciones

| HTTP | Código | Tratamiento |
| --- | --- | --- |
| 409 | LIST_LIMIT_REACHED, WISH_LIMIT_REACHED, CONTACT_LIMIT_REACHED, IMAGE_LIMIT_REACHED | Conservar el contenido. Revisar el uso del recurso que alcanzó su límite. |
| 403 | PREMIUM_REQUIRED | Se necesita cobertura PREMIUM para la función solicitada. |
| 409 | KEY_CONFLICT, PENDING_ORDER, ALREADY_ACTIVE, NO_RENEWAL | Actualizar el estado de la suscripción antes de decidir la siguiente acción. |

## Contactos

| HTTP | Código | Tratamiento |
| --- | --- | --- |
| 400 | INVALID | Comprobar el identificador, la acción o un intento de agregarse a sí mismo. |
| 403 | FORBIDDEN | Respetar el rol del usuario y la dirección de la solicitud. |
| 404 | NOT_FOUND | Cuenta, QR o vínculo no disponible. Se utiliza también ante bloqueos para preservar la privacidad. |
| 409 | RELATION_CONFLICT | Actualizar los contactos. La solicitud ya existe o su estado cambió. |
| 409 | CONTACT_LIMIT_REACHED | La solicitud sigue pendiente. Revisar el cupo antes de volver a aceptar. |
| 429 | THROTTLED | Esperar antes de realizar más búsquedas. |

## Administración

- 401 UNAUTHENTICATED exige completar el inicio de sesión y el segundo factor.
- 403 FORBIDDEN indica que el rol no autoriza la operación. Un CSRF inválido devuelve 403 CSRF.
- 404 NOT_FOUND se aplica a un cliente o reporte no disponible. El directorio excluye administradores.
- 409 STATE_CONFLICT indica que la transición ya no es posible. Actualizar antes de decidir otra acción.
