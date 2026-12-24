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
| 005-5 | RN-20 al guardar varias tallas con visibilidades diferentes | Mantener cada valor y sus destinatarios independientes sin alterar listas, foto o cumpleaños. |
| 005-6 | Se rompe o bloquea una relación | Revocar la lectura y las asignaciones individuales. Una nueva amistad no recupera selecciones anteriores. |
| 005-7 | PUT con un valor vacío, una categoría desconocida o un destinatario no autorizado | Rechazar todo el cambio y conservar las preferencias anteriores. |
| 005-8 | El titular elimina un valor o toda la colección | Retirar también los permisos que pertenecían a los valores eliminados. |
| 005-9 | Una cuenta sin sesión o administrativa intenta entrar | Exigir una sesión de cliente. Las respuestas compartidas nunca incluyen políticas ni destinatarios. |
