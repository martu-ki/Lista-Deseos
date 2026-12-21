# 008 · Seguridad y recuperación · Tareas

[Índice](../../README.md) · [Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

- [ ] Revisar SEG-01 a SEG-04, RF-03, RF-05 y verificar la cobertura de los contratos de API.
- [ ] Modelar y migrar los datos de secretos, hashes, intentos y eventos.
- [ ] Integrar con 001 y precisar umbrales y verificación reforzada antes de implementar.
- [ ] Implementar en React la siguiente funcionalidad: activación totp, recuperación y alertas.

## Pruebas y evidencias

- [ ] 008-1 · CA-04 y RN-21 ante TOTP administrativo incorrecto → registrar fallo sin crear sesión autenticada.
- [ ] 008-2 · RN-22 y RN-28 al activar en cualquier plan → entregar diez códigos y rechazar cada uno tras usarlo.
- [ ] 008-3 · RN-23 y RN-24 al revisar persistencia → verificar Argon2id, secreto cifrado y códigos con hash.
- [ ] 008-4 · RN-25 al alcanzar el umbral → limitar intentos.
- [ ] 008-5 · RN-26 y RN-27 al desactivar → exigir verificación reforzada y notificar el cambio.
- [ ] Adjuntar resultados por caso y revisar la trazabilidad con los ADR.

- [ ] Validar las respuestas y los permisos del módulo [008](../../docs/api/README.md#008) frente a OpenAPI y adjuntar evidencia.
