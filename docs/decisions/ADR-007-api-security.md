# ADR-007 · Sesiones y contratos REST

**Aprobada (ACCEPTED)** · [Catálogo y contrato](../api/README.md) · [Índice](../../README.md)

## Contexto

La aplicación web comparte origen con la API. El navegador usa sesiones revocables y el proveedor de pagos se autentica por separado.

## Decisión y consecuencias

- Prefijo /api/v1, JSON, UUID, fechas ISO 8601, instantes UTC. Colecciones con items y next_cursor, 25 elementos propuestos por página, orden estable por creación e id. PUT sustituye los campos editables. PATCH aplica transiciones. Para SELECTED_CONTACTS, recipients contiene UUID de cuentas aceptadas. Otros niveles requieren lista vacía. El servidor calcula rol, plan y titularidad.
- Servir por HTTPS. Cookie sessionid Secure, HttpOnly, SameSite=Lax. GET /auth/csrf establece la cookie CSRF y entrega csrfToken. Enviar X-CSRFToken en mutaciones del navegador, incluso en login. Renovar tras autenticación. El webhook usa firma independiente. Configurar explícitamente la protección en vistas anónimas y normalizar errores de autenticación de DRF.
- Solo AUTHENTICATED crea la sesión plena. TOTP_REQUIRED y ENROLL_REQUIRED incluyen challenge efímero y expires_at. Vincularlo a usuario, navegador y propósito. Verificar contraseña y correo antes de permitir alta administrativa. Confirmar alta entrega diez códigos y exige nuevo login. Recuperar con contraseña y código válido consume el código y exige enrolamiento nuevo. Para desactivar, usar /me/reauth y aportar TOTP. Prohibir desactivación administrativa. Aplicar RN-23 a RN-28 y alertas. Definir tiempos, umbrales y procedimiento de pérdida total antes de producción.
- x-access expresa acceso mínimo. public admite solicitudes sin sesión, auth exige sesión completa, client exige cliente, premium además exige cobertura, admin exige administrador con segundo factor y signed exige firma. Registrar intentos de acceso administrativo denegados. Validar tipo real y tamaño de imágenes antes de persistir. No descargar enlaces externos desde el servidor.
- Respuestas 200 con representación, 201 al crear recursos indicados, 204 sin cuerpo. 400 por validación, 401 por sesión ausente, 403 por permiso o CSRF, 404 para ocultar recursos privados, 409 por cuota o transición, 429 por frecuencia. Errores con code estable, message legible y request_id. Ejemplo CA-01 para POST /lists/{listId}/wishes con cuerpo {"title":"Auriculares"} y veinte deseos ya creados:

```json
{"code":"WISH_LIMIT_REACHED","message":"Alcanzaste los 20 deseos de GRATIS. Puedes ampliar tu plan a PREMIUM.","request_id":"7ad89e71-83bb-4a93-b526-883ef09eaf09"}
```
