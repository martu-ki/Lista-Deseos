# 005 · Preferencias

[Índice](../../README.md) · [Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

## Alcance

Editar gustos y elegir destinatarios.

**Requisitos** — RF-07, RF-10, SEG-02

**Decisiones** — [ADR-003](../../docs/decisions/ADR-003-privacy.md)

## Criterios de aceptación

| Caso | Referencia y condición | Resultado esperado |
| --- | --- | --- |
| 005-1 | RF-07 al guardar azul, M, camiseta y casual | recuperar los cuatro valores como titular |
| 005-2 | RN-20 al consultar como contacto con permisos iniciales | mostrar todo salvo la talla |
| 005-3 | RN-20 al compartir talla solo con Ana | ocultarla a otros contactos |
| 005-4 | SEG-02 al conocer solo el nombre | no revelar gustos privados |
