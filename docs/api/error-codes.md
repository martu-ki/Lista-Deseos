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
