# 007 · Administración · Tareas

[Índice](../../README.md) · [Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

- [ ] Revisar RF-03, SEG-01 y verificar la cobertura de los contratos de API.
- [ ] Modelar y migrar los datos de estados, motivos, actor, recurso y fecha.
- [ ] Validar rol y segundo factor antes de consultar datos.
- [ ] Implementar en React la siguiente funcionalidad: panel, usuarios, suscripciones, reportes y auditoría.

## Pruebas y evidencias

- [ ] 007-1 · CA-02 y RN-11 al acceder como cliente → devolver HTTP 403 sin datos y registrar intento.
- [ ] 007-2 · RN-08 al crear administradores fuera del proceso autorizado → denegar.
- [ ] 007-3 · RN-09 y RN-10 al suspender → exigir motivo y auditar el cambio.
- [ ] 007-4 · RN-12 al consultar usuarios → excluir contraseñas y contenido privado.
- [ ] 007-5 · RN-11 al borrar auditoría o elevar el rol propio → denegar.
- [ ] Adjuntar resultados por caso y revisar la trazabilidad con los ADR.

- [ ] Validar las respuestas y los permisos del módulo [007](../../docs/api/README.md#007) frente a OpenAPI y adjuntar evidencia.
