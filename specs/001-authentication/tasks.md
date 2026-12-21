# 001 · Autenticación · Tareas

[Índice](../../README.md) · [Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

- [ ] Revisar RF-02, RF-03, RF-11, SEG-03, SEG-04 y verificar la cobertura de los contratos de API.
- [ ] Modelar y migrar los datos de cuenta, correo verificado, rol y sesiones.
- [ ] Validar estado y credenciales antes del desafío de 008.
- [ ] Implementar en React la siguiente funcionalidad: registro, login y cierre de sesiones.

## Pruebas y evidencias

- [ ] 001-1 · RN-07 cuando se pide rol administrador en el registro público → solo puede crearse un cliente GRATIS.
- [ ] 001-2 · RF-03 con correo sin verificar o cuenta suspendida → denegar acceso protegido.
- [ ] 001-3 · SEG-04 al reutilizar una sesión cerrada → denegar la consulta del perfil.
- [ ] Adjuntar resultados por caso y revisar la trazabilidad con los ADR.

- [ ] Validar las respuestas y los permisos del módulo [001](../../docs/api/README.md#001) frente a OpenAPI y adjuntar evidencia.
