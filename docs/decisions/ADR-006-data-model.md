# ADR-006 · Persistencia y consistencia

**Aprobada (ACCEPTED)** · [Modelo MySQL](../database/er-model.md) · [Índice](../../README.md)

## Contexto

Los permisos y límites deben mantenerse ante peticiones concurrentes. Una comprobación exclusiva en la interfaz sería insuficiente.

## Decisión y consecuencias

1. **Cuotas**. Bloquear la cuenta del propietario dentro de transaction.atomic antes de contar y crear. Para aceptar un contacto, bloquear ambas cuentas por UUID ascendente, comprobar bloqueos y cuotas de ambas y luego cambiar el estado. Desde 19 deseos dos altas simultáneas en GRATIS deben producir un 201 y un 409. Una baja de plan conserva los datos. Solo se bloquean incorporaciones que excedan la cuota.
2. **Visibilidad**. Resolver propietario, bloqueo, relación ACCEPTED, política y destinatarios en cada petición, incluidas imágenes. Un bloqueo anula la visibilidad entre las partes. Filtrar antes de paginar. Nunca exponer destinatarios al visitante. Enviar Cache-Control: private, no-store en respuestas personales. La revocación rige desde la confirmación y no puede retirar copias ya descargadas.
3. **Contactos**. Solo el destinatario acepta o rechaza PENDING. El remitente puede cancelar. Cualquiera puede eliminar ACCEPTED o bloquear. Solo quien bloqueó puede desbloquear. Para volver a compartir hace falta otra aceptación. Una acción incompatible devuelve 409.
4. **Pago**. El servidor toma el precio de plan. Un checkout pendiente no activa beneficios. Verificar firma, identidad, monto, moneda CLP y estado con el proveedor antes de acreditar. Confirmaciones repetidas reciben 204 sin ampliar cobertura. La cancelación mantiene PREMIUM hasta covered_until. Mercado Pago sigue en evaluación. El evento del contrato representa el adaptador interno. La firma y el cuerpo reales se definirán al elegir proveedor.
