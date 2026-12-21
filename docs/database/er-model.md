# Modelo lógico · MySQL 8.4 / InnoDB

[ADR-006](../decisions/ADR-006-data-model.md) · [Diccionario](data-dictionary.md) · [Contrato](../api/openapi.json)

Cada tabla incluye id (PK, UUID en BINARY(16)) y created_at (DATETIME(6) UTC). La API serializa UUID como texto. En el diccionario, ! indica UNIQUE, ? admite NULL y → identifica una FK a id. Las demás columnas son obligatorias. Las referencias a cuenta tienen nombres de rol cuando intervienen varias personas.

```mermaid
erDiagram
    account ||--o| profile : account_id
    policy ||--o| profile : photo_policy
    policy ||--o| profile : birthday_policy
    account ||--o{ session : account_id
    account ||--o{ challenge : account_id
    account ||--o| totp : account_id
    account ||--o{ recovery_code : account_id
    account ||--o{ relation : low_id
    account ||--o{ relation : high_id
    account ||--o{ relation : sender_id
    account ||--o{ block : blocker_id
    account ||--o{ block : blocked_id
    account ||--o{ policy : owner_id
    policy ||--o{ recipient : policy_id
    relation ||--o{ recipient : relation_id
    account ||--o{ preference : account_id
    policy ||--o| preference : policy_id
    account ||--o{ wishlist : account_id
    policy ||--o| wishlist : policy_id
    wishlist ||--o{ wish : wishlist_id
    wish ||--o{ image : wish_id
    account ||--o| subscription : account_id
    plan ||--o{ subscription : plan_id
    account ||--o{ checkout : account_id
    checkout ||--o{ payment_event : checkout_id
    account ||--o{ report : reporter_id
    account ||--o{ report : subject_id
    account |o--o{ audit : actor_id
    account ||--o{ outbox : account_id
```


## Integridad y consultas

- Usar utf8mb4, claves normalizadas para correo y nombre de usuario, importes enteros sin signo en CLP, DATE para cumpleaños y eventos, DATETIME(6) para instantes, JSON para payload y VARCHAR con CHECK para estados según OpenAPI. Las cuotas NULL son ilimitadas. Plan FREE con precios cero y cuotas 1/20/15/1. PREMIUM con precios 1990/19900 y cinco imágenes.
- Crear cuenta, perfil, políticas iniciales y suscripción FREE del cliente en una transacción. Administradores sin suscripción. El QR contiene un identificador aleatorio de descubrimiento, nunca un secreto de sesión.
- UNIQUE relation(low_id, high_id), CHECK low_id < high_id y sender_id en ese par. El destinatario es el otro miembro. Indexar (low_id,state) y (high_id,state). UNIQUE block(blocker_id,blocked_id), prohibir autorreferencias. Conservar bloqueos por dirección. Al desbloquear, seguir en BLOCKED si existe otro bloqueo o pasar a REMOVED. No restaurar permisos.
- UNIQUE recipient(policy_id,relation_id). Cada política corresponde a un único recurso y su titular. Validar la propiedad en el servicio dentro de la transacción. Solo aceptar relaciones vigentes del titular. Borrar destinatarios al romper el vínculo. El propietario siempre ve sus datos. Cumpleaños y talla empiezan en PRIVATE. Foto, listas y demás gustos en CONTACTS. Correo y teléfono se excluyen del perfil compartido.
- Índices wishlist(account_id,created_at), wish(wishlist_id,created_at), preference(account_id,kind), audit(created_at,id) y outbox(sent_at,created_at). UNIQUE image(wish_id,position). Al borrar una lista, eliminar deseos, imágenes y políticas asociadas en la transacción y encolar limpieza de objetos tras confirmar. Restringir borrado de cuentas con registros financieros.
- UNIQUE checkout(account_id,idem_key) y payment_event(provider,event_ref). Una referencia de pago puede tener varios eventos. Bloquear el checkout y evitar aplicar dos veces la misma liquidación mediante un estado de liquidación persistido en checkout (settled_at). Registrar evento, actualización de cobertura y notificación en la misma transacción.
- Consumir códigos y desafíos mediante actualización condicional con consumed_at IS NULL y control de expiración para desafíos. Si ninguna fila cambia, rechazar. Invalidar sesiones al suspender o cambiar contraseña. Las tablas session y challenge expresan necesidades lógicas que pueden cubrir los componentes de Django.
- Permitir solo inserción y lectura de auditoría al usuario de aplicación. No guardar secretos ni datos de tarjeta en eventos, motivos o trazas. El procesador de outbox reintenta por dedup_key y consulta de nuevo la visibilidad antes de enviar recordatorios.
