# 002 · Perfil personal

[Índice](../../README.md) · [Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

## Alcance

Permitir al titular editar su nombre público, @usuario, teléfono y cumpleaños, gestionar su fotografía, ajustar quién ve cada dato compartible y cambiar la contraseña. El correo verificado continúa como identificador de acceso de solo lectura.

**Requisitos** — RF-04, RF-05, SEG-01

**Decisiones** — [ADR-002](../../docs/decisions/ADR-002-roles.md) · [ADR-003](../../docs/decisions/ADR-003-privacy.md) · [ADR-004](../../docs/decisions/ADR-004-authentication.md)

## Criterios de aceptación

| Caso | Referencia y condición | Resultado esperado |
| --- | --- | --- |
| 002-1 | RF-04 al guardar y recargar | mostrar los cambios al titular |
| 002-2 | SEG-01 al intentar editar un perfil ajeno | rechazar sin modificar datos |
| 002-3 | RF-05 y RN-27 tras cambiar la contraseña | enviar alerta y aceptar solo la nueva |
| 002-4 | Subir foto JPEG, PNG o WebP de hasta 5 MiB y 16 megapíxeles | Ver la imagen normalizada tras guardar. Rechazar contenido inválido sin reemplazar la anterior. Al quitarla dejar de servirla. |
| 002-5 | Un contacto aceptado abre el perfil inicial | Puede ver la foto. No recibe teléfono, correo ni cumpleaños. Un desconocido solo recibe identificador, usuario y nombre público. |
| 002-6 | Elegir contactos concretos para un campo | Solo contactos autorizados pueden verlo. Revalidar la relación en cada lectura incluso al acceder directamente a la foto. |
| 002-7 | Guardar un usuario duplicado, fecha futura o contraseña actual errónea | Rechazar la operación sin cambios parciales. |
| 002-8 | Cambiar contraseña con sesiones abiertas y TOTP activo | Revocar todas las sesiones y desafíos. Mantener el segundo factor para la próxima autenticación. |

La configuración de foto y cumpleaños es independiente. No se permite elegir una cuenta sin relación aceptada. La creación de contactos pertenece al módulo 004.
