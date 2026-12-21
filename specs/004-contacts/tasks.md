# 004 · Contactos · Tareas

[Índice](../../README.md) · [Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

- [ ] Revisar RF-08, RF-09, RF-10, SEG-02 y verificar la cobertura de los contratos de API.
- [ ] Modelar y migrar los datos de relaciones, solicitudes y bloqueos.
- [ ] Resolver ambos identificadores a la misma cuenta y verificar cupos al aceptar.
- [ ] Implementar en React la siguiente funcionalidad: buscar por qr o @usuario y gestionar solicitudes.

## Pruebas y evidencias

- [ ] 004-1 · CA-03 y RN-17 a RN-18 al eliminar a Natalia → impedir inmediatamente que lea la lista de Martina por el enlace anterior.
- [ ] 004-2 · RN-13 y RN-16 al escanear un QR → identificar la cuenta sin conceder acceso hasta aceptar.
- [ ] 004-3 · RN-14 y RN-15 al solicitar amistad propia o duplicada → no crear vínculo.
- [ ] 004-4 · RN-19 durante un bloqueo → rechazar solicitudes del bloqueado.
- [ ] 004-5 · D-01 con 15 contactos GRATIS → impedir aceptar otro.
- [ ] Adjuntar resultados por caso y revisar la trazabilidad con los ADR.

- [ ] Validar las respuestas y los permisos del módulo [004](../../docs/api/README.md#004) frente a OpenAPI y adjuntar evidencia.
