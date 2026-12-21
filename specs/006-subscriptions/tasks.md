# 006 · Planes y suscripciones · Tareas

[Índice](../../README.md) · [Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

- [ ] Revisar RF-01, RF-06 y verificar la cobertura de los contratos de API.
- [ ] Modelar y migrar los datos de plan, estado, período cubierto y pagos.
- [ ] Centralizar cuotas y evaluar Mercado Pago mediante un adaptador que descarte confirmaciones duplicadas.
- [ ] Implementar en React la siguiente funcionalidad: portada, contratación, cancelación y beneficios.

## Pruebas y evidencias

- [ ] 006-1 · RN-01 y RN-06 al registrarse → iniciar en GRATIS con seguridad completa.
- [ ] 006-2 · RF-01 al abrir la portada → mostrar servicio, precios, registro e inicio de sesión.
- [ ] 006-3 · RN-02 y RN-03 al contratar → activar PREMIUM solo al confirmar pago.
- [ ] 006-4 · RN-04 y RN-05 al cancelar con 30 deseos → mantener beneficios hasta vencer, conservar los 30 y bloquear altas por encima del límite.
- [ ] 006-5 · D-01 al activar PREMIUM → habilitar personalización, recordatorios, eventos e historial.
- [ ] Adjuntar resultados por caso y revisar la trazabilidad con los ADR.

- [ ] Validar las respuestas y los permisos del módulo [006](../../docs/api/README.md#006) frente a OpenAPI y adjuntar evidencia.
