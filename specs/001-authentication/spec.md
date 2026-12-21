# 001 · Autenticación

[Índice](../../README.md) · [Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

## Alcance

Registro, login y cierre de sesiones.

**Requisitos** — RF-02, RF-03, RF-11, SEG-03, SEG-04

**Decisiones** — [ADR-002](../../docs/decisions/ADR-002-roles.md) · [ADR-004](../../docs/decisions/ADR-004-authentication.md)

## Criterios de aceptación

| Caso | Referencia y condición | Resultado esperado |
| --- | --- | --- |
| 001-1 | RN-07 cuando se pide rol administrador en el registro público | solo puede crearse un cliente GRATIS |
| 001-2 | RF-03 con correo sin verificar o cuenta suspendida | denegar acceso protegido |
| 001-3 | SEG-04 al reutilizar una sesión cerrada | denegar la consulta del perfil |
| 001-4 | RF-01 al abrir la portada | Mostrar propósito, precios, límites, alta y acceso. Distinguir los beneficios futuros de PREMIUM. |
| 001-5 | RF-02 al recibir un enlace | Confirmar con POST una única vez en 24 horas. Permitir reenvío desde login. |
| 001-6 | RF-03 con una sesión de cliente | Denegar GET /admin/session con 403 y registrar el intento. |
| 001-7 | SEG-04 al revocar una sesión de otra pestaña o dispositivo | Denegar su siguiente consulta de cuenta. |

Los enlaces llevan un token firmado en el fragmento. El servidor solo lo recibe al confirmar. La sesión dura hasta 12 horas. La verificación del administrador también requiere correo. El acceso administrativo de esta fase comprueba el rol sin conceder las operaciones futuras de 007.
