# 008 · Seguridad y recuperación

[Índice](../../README.md) · [Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

## Alcance

Activación TOTP, recuperación y alertas.

**Requisitos** — SEG-01 a SEG-04, RF-03, RF-05

**Decisiones** — [ADR-004](../../docs/decisions/ADR-004-authentication.md) · [ADR-002](../../docs/decisions/ADR-002-roles.md)

## Criterios de aceptación

| Caso | Referencia y condición | Resultado esperado |
| --- | --- | --- |
| 008-1 | CA-04 y RN-21 ante TOTP administrativo incorrecto | registrar fallo sin crear sesión autenticada |
| 008-2 | RN-22 y RN-28 al activar en cualquier plan | entregar diez códigos y rechazar cada uno tras usarlo |
| 008-3 | RN-23 y RN-24 al revisar persistencia | verificar Argon2id, secreto cifrado y códigos con hash |
| 008-4 | RN-25 al alcanzar el umbral | limitar intentos |
| 008-5 | RN-26 y RN-27 al desactivar | exigir verificación reforzada y notificar el cambio |

## Política de Fase 1

- Cada desafío pertenece al navegador y la cuenta, caduca a los cinco minutos y admite cinco errores. TOTP usa seis dígitos, pasos de 30 segundos y tolerancia de un paso. El último paso aceptado no puede repetirse.
- En cinco minutos se admiten diez intentos por acción y correo, tres para reenvío y cuarenta por acción y dirección de conexión. Un exceso devuelve 429. Detrás del proxy local se comparte el límite por conexión.
- Un cliente confirma contraseña y un TOTP nuevo para desactivar. Los administradores no pueden hacerlo. La recuperación requiere contraseña y un código de un solo uso, tras lo cual debe configurarse otro autenticador.
- El servidor guarda secretos cifrados y resúmenes HMAC de códigos aleatorios. Al cambiar de factor invalida sesiones y notifica por correo. La pérdida de dispositivo y de todos los códigos no tiene vía automática.
