# 005 · Preferencias · Tareas

[Índice](../../README.md) · [Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

- [x] Revisar RF-07, RF-10, SEG-02 y verificar la cobertura de los contratos de API.
- [x] Modelar y migrar los datos de colores, tallas, tipos, estilos y visibilidad.
- [x] Filtrar campos en el servidor según la relación de 004.
- [x] Implementar en React la siguiente funcionalidad: editar gustos y elegir destinatarios.

## Pruebas y evidencias

- [x] 005-1 · RF-07 al guardar azul, M, camiseta y casual → recuperar los cuatro valores como titular.
- [x] 005-2 · RN-20 al consultar como contacto con permisos iniciales → mostrar todo salvo la talla.
- [x] 005-3 · RN-20 al compartir talla solo con Ana → ocultarla a otros contactos.
- [x] 005-4 · SEG-02 al conocer solo el nombre → no revelar gustos privados.
- [x] Adjuntar resultados por caso y revisar la trazabilidad con los ADR.

- [x] Validar las respuestas y los permisos del módulo [005](../../docs/api/README.md#005) frente a OpenAPI y adjuntar evidencia.
- [x] 005-5 · Varias tallas con destinatarios propios y permisos independientes de las listas.
- [x] 005-6 · Revocar el vínculo y comprobar que una nueva aceptación no restaura permisos individuales.
- [x] 005-7 · Rechazar cambios inválidos sin perder valores existentes.
- [x] 005-8 · Retirar valores y políticas sin afectar a otros recursos.
- [x] 005-9 · Verificar sesiones, roles y respuesta compartida mínima.

## Evidencia de la Fase 6

| Casos | Pruebas |
| --- | --- |
| 005-1 a 005-5 | test_preferences_visibility, valores iniciales y selección de destinatarios en React |
| 005-5, 005-6, 005-8 | test_revocation_and_separate_policies, borrado con confirmación |
| 005-7 y 005-9 | test_invalid_replacement_is_atomic, test_admin_cannot_read_or_change_preferences |
| RF-10 y SEG-02 | Vista de contacto con y sin datos compartidos |

[Pruebas Django](../../backend/tests/test_preferences.py) · [Pruebas React](../../frontend/src/Preferences.test.tsx) · [Migración](../../backend/accounts/migrations/0005_preference.py)

Desde backend ejecutar pytest contra MySQL aislado y python -m openapi_spec_validator ../docs/api/openapi.json. Desde frontend ejecutar npm test y npm run build. La verificación local completa pasó 33 pruebas de Django y 22 de React. El contrato OpenAPI es válido.
