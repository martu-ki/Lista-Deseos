# 005 · Preferencias · Tareas

[Índice](../../README.md) · [Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

- [ ] Revisar RF-07, RF-10, SEG-02 y verificar la cobertura de los contratos de API.
- [ ] Modelar y migrar los datos de colores, tallas, tipos, estilos y visibilidad.
- [ ] Filtrar campos en el servidor según la relación de 004.
- [ ] Implementar en React la siguiente funcionalidad: editar gustos y elegir destinatarios.

## Pruebas y evidencias

- [ ] 005-1 · RF-07 al guardar azul, M, camiseta y casual → recuperar los cuatro valores como titular.
- [ ] 005-2 · RN-20 al consultar como contacto con permisos iniciales → mostrar todo salvo la talla.
- [ ] 005-3 · RN-20 al compartir talla solo con Ana → ocultarla a otros contactos.
- [ ] 005-4 · SEG-02 al conocer solo el nombre → no revelar gustos privados.
- [ ] Adjuntar resultados por caso y revisar la trazabilidad con los ADR.

- [ ] Validar las respuestas y los permisos del módulo [005](../../docs/api/README.md#005) frente a OpenAPI y adjuntar evidencia.
