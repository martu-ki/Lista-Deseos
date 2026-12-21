# ADR-003 · Contactos y privacidad

**D-03 · Aprobada (ACCEPTED)** · [Índice](../../README.md)

## Contexto y alternativas

Encontrar a alguien por QR o nombre no demuestra su consentimiento. Se descarta compartir datos automáticamente al escanear.

## Decisión

La solicitud expresa el consentimiento del remitente y la aceptación el del destinatario. Cada titular elige qué compartir. PRIVATE significa solo el titular, CONTACTS abarca contactos aceptados y SELECTED_CONTACTS solo los contactos aceptados elegidos.

## Alcance y consecuencias

| Datos | Visibilidad inicial |
| --- | --- |
| Nombre público y @usuario | Usuarios registrados |
| Foto, lista de deseos y preferencias de regalos salvo tallas | CONTACTS |
| Tallas y cumpleaños | PRIVATE |
| Correo, teléfono e información de pago | Privados |

Estados de relación: `PENDING` al solicitar, `ACCEPTED` al aceptar, `REJECTED` al rechazar, `CANCELLED` al retirar la solicitud, `REMOVED` al eliminar el contacto y `BLOCKED` al bloquear. La visibilidad se evalúa en cada consulta, incluso al usar enlaces guardados.

## Reglas de negocio

- **RN-13** La vinculación exige solicitud y aceptación.
- **RN-14** Nadie puede agregarse a sí mismo.
- **RN-15** Se impiden solicitudes pendientes duplicadas.
- **RN-16** El QR identifica la cuenta sin otorgar acceso privado.
- **RN-17** Cualquiera de las partes puede eliminar el vínculo.
- **RN-18** Eliminar un contacto revoca inmediatamente el acceso derivado del vínculo.
- **RN-19** El bloqueo impide nuevas solicitudes del usuario bloqueado mientras esté vigente.
- **RN-20** Cada titular configura la visibilidad de sus listas y preferencias de forma independiente.
