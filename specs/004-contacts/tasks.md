# 004 · Contactos · Tareas

[Índice](../../README.md) · [Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

- [x] Revisar RF-08, RF-09, RF-10, SEG-02 y verificar la cobertura de los contratos de API.
- [x] Verificar el modelo existente de relaciones, solicitudes y bloqueos. La Fase 5 reutiliza las tablas de cuentas y los permisos de 002 sin migración.
- [x] Resolver ambos identificadores a la misma cuenta y verificar cupos al aceptar.
- [x] Implementar en React la siguiente funcionalidad: buscar por QR o @usuario y gestionar solicitudes.

## Pruebas y evidencias

- [x] 004-1 · CA-03 y RN-17 a RN-18 al eliminar a Natalia → impedir inmediatamente que lea la lista de Martina por el enlace anterior.
- [x] 004-2 · RN-13 y RN-16 al escanear un QR → identificar la cuenta sin conceder acceso hasta aceptar.
- [x] 004-3 · RN-14 y RN-15 al solicitar amistad propia o duplicada → no crear vínculo.
- [x] 004-4 · RN-19 durante un bloqueo → rechazar solicitudes del bloqueado.
- [x] 004-5 · D-01 con 15 contactos GRATIS → impedir aceptar otro.
- [x] Adjuntar resultados por caso y revisar la trazabilidad con los ADR.

- [x] Validar las respuestas y los permisos del módulo [004](../../docs/api/README.md#004) frente a OpenAPI y adjuntar evidencia.
- [x] 004-6 · Permisos según dirección, solicitudes simultáneas y rechazo de IDs antiguos.
- [x] 004-7 · Bloqueo directo, repetición y desbloqueo sin consentimiento implícito.
- [x] 004-8 · Eliminar destinatarios elegidos al revocar el vínculo.
- [x] 004-9 · Descartar identificadores inválidos y cuentas no disponibles.

## Evidencia de la Fase 5

| Casos | Pruebas automatizadas |
| --- | --- |
| 004-1 y 004-8 | test_visibility_and_removal, test_lists_and_files |
| 004-2, 004-3 y 004-6 | test_discovery_and_consent, test_simultaneous_crossed_requests |
| 004-4 y 004-7 | test_direct_block, flujo React de bloqueo y desbloqueo |
| 004-5 y 004-9 | test_invalid_targets_and_limits, test_contact_limits_on_both_sides |
| QR y consentimiento | Búsqueda sin envío automático, lectura de QR generado, cámara simulada, permiso denegado y cierre del dispositivo |

[API](../../backend/tests/test_contacts.py) · [Listas](../../backend/tests/test_wishes.py) · [Cuotas](../../backend/tests/test_subscriptions.py) · [React](../../frontend/src/Contacts.test.tsx)

Ejecutar pytest en backend sobre una base MySQL de pruebas y npm test en frontend. Las suites locales pasaron 29 y 17 pruebas respectivamente. OpenAPI se validó con openapi_spec_validator. Para la comprobación manual, utilizar dos sesiones distintas de la misma instalación, intercambiar un QR y contrastar el acceso a una lista antes de aceptar y después de eliminar.

RF-10 y SEG-02 se aplican aquí a la autorización del vínculo y al filtrado de datos. Los campos de preferencias, incluidas las tallas, corresponden a los casos 005-1 a 005-4.
