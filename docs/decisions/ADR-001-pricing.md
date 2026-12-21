# ADR-001 · Planes y pagos

**D-01 · Aprobada (ACCEPTED)** · [Índice](../../README.md)

## Contexto y alternativas

Permitir el uso cotidiano gratuito y financiar funciones de organización y personalización. Se descarta exigir una suscripción para compartir regalos.

## Decisión

Modelo freemium. PREMIUM cuesta $1.990 CLP al mes o $19.900 CLP al año. Se evaluará Mercado Pago como primera opción mediante un adaptador sustituible. La selección del proveedor y la validación comercial quedan fuera de esta decisión.

## Alcance y consecuencias

| Prestación | GRATIS | PREMIUM |
| --- | --- | --- |
| Listas | 1 | Sin límite de plan |
| Deseos por lista | 20 | Sin límite de plan |
| Contactos | 15 | Sin límite de plan |
| Imágenes por deseo | 1 | 5 |
| Registro, perfil, preferencias, enlaces, QR, búsqueda y 2FA | Sí | Sí |
| Listas por evento, personalización visual, recordatorios de cumpleaños e historial de deseos cumplidos | No | Sí |

Estados previstos: `FREE`, `PENDING_PAYMENT`, `ACTIVE`, `PAST_DUE`, `CANCELLED` y `EXPIRED`. La fecha de fin de cobertura determina los beneficios tras cancelar. Antes de integrar pagos se debe precisar el tratamiento de pagos atrasados y de los cambios entre períodos mensuales y anuales.

## Reglas de negocio

- **RN-01** Toda cuenta de cliente comienza en GRATIS.
- **RN-02** El cliente puede contratar PREMIUM en cualquier momento.
- **RN-03** Solo un pago confirmado activa PREMIUM.
- **RN-04** Cancelar conserva los beneficios hasta el fin del período pagado.
- **RN-05** Al volver a GRATIS se conservan los datos y se bloquean las altas que excedan cada límite.
- **RN-06** Ambos planes incluyen todas las funciones de seguridad.
