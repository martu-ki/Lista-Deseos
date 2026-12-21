# 003 · Listas de deseos · Tareas

[Índice](../../README.md) · [Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

- [ ] Revisar RF-06 y verificar la cobertura de los contratos de API.
- [ ] Modelar y migrar los datos de listas, deseos, imágenes y eventos.
- [ ] Aplicar cuotas de 006 y comprobar permisos de 004 en cada lectura.
- [ ] Implementar en React la siguiente funcionalidad: alta de deseos con enlaces e imágenes, listas por evento e historial.

## Pruebas y evidencias

- [ ] 003-1 · CA-01 con 20 deseos GRATIS al añadir otro → conservar los 20, informar del límite y ofrecer PREMIUM.
- [ ] 003-2 · RF-06 al guardar Auriculares con enlace → recuperar ambos al recargar.
- [ ] 003-3 · D-01 al superar una imagen en GRATIS o cinco en PREMIUM → rechazar la adicional.
- [ ] 003-4 · D-01 al crear una segunda lista por evento → permitir en PREMIUM y denegar en GRATIS.
- [ ] Adjuntar resultados por caso y revisar la trazabilidad con los ADR.

- [ ] Validar las respuestas y los permisos del módulo [003](../../docs/api/README.md#003) frente a OpenAPI y adjuntar evidencia.
