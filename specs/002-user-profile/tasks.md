# 002 · Perfil personal · Tareas

[Índice](../../README.md) · [Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

- [ ] Revisar RF-04, RF-05, SEG-01 y verificar la cobertura de los contratos de API.
- [ ] Modelar y migrar los datos de titular, foto y cumpleaños.
- [ ] Separar campos públicos y privados y comprobar titularidad.
- [ ] Implementar en React la siguiente funcionalidad: editar perfil y contraseña.

## Pruebas y evidencias

- [ ] 002-1 · RF-04 al guardar y recargar → mostrar los cambios al titular.
- [ ] 002-2 · SEG-01 al intentar editar un perfil ajeno → rechazar sin modificar datos.
- [ ] 002-3 · RF-05 y RN-27 tras cambiar la contraseña → enviar alerta y aceptar solo la nueva.
- [ ] Adjuntar resultados por caso y revisar la trazabilidad con los ADR.

- [ ] Validar las respuestas y los permisos del módulo [002](../../docs/api/README.md#002) frente a OpenAPI y adjuntar evidencia.
