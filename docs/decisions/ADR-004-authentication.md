# ADR-004 · Autenticación y recuperación

**D-04 · Aprobada (ACCEPTED)** · [Índice](../../README.md)

## Contexto y alternativas

Se necesita proteger las operaciones privilegiadas y prever la pérdida del dispositivo. Se descarta limitar el segundo factor a PREMIUM.

## Decisión

Contraseña y correo verificado para todas las cuentas. TOTP opcional para clientes y obligatorio para administradores. Todos pueden cerrar sesiones activas y recibir alertas de seguridad.

## Alcance y consecuencias

Al activar TOTP se entregan diez códigos de recuperación de un solo uso. Tras validar la contraseña y un código disponible, se consume el código, se permite reconfigurar el autenticador y se notifica al titular. Si se pierden ambos medios, se exige verificación reforzada de identidad. Su procedimiento detallado debe especificarse antes de habilitar esa vía.

La implementación deberá probar compatibilidad con Google Authenticator, Microsoft Authenticator y 2FAS.

## Reglas de negocio

- **RN-21** El administrador debe configurar y superar el segundo factor antes de acceder a funciones administrativas.
- **RN-22** Cualquier cliente puede activar TOTP en ambos planes.
- **RN-23** Las contraseñas se almacenan con Argon2id.
- **RN-24** Los secretos TOTP se cifran y los códigos de recuperación se almacenan mediante hash.
- **RN-25** Se limitan los intentos fallidos de autenticación.
- **RN-26** Desactivar 2FA requiere verificación reforzada.
- **RN-27** Los cambios de contraseña y de segundo factor generan notificaciones de seguridad.
- **RN-28** Cada código de recuperación se acepta una sola vez.
