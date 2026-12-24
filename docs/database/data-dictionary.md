# Diccionario de datos · MySQL 8.4

[Modelo y restricciones](er-model.md) · [Contrato](../api/openapi.json)

Cada tabla incluye id (PK, UUID en BINARY(16)) y created_at (DATETIME(6) UTC). La API serializa UUID como texto. En el diccionario, ! indica UNIQUE, ? admite NULL y → identifica una FK a id. Las demás columnas son obligatorias. Las referencias a cuenta tienen nombres de rol cuando intervienen varias personas.

| Tabla | Campos de negocio y referencias |
| --- | --- |
| account | `username!`, `email!`, `password_hash`, `role`, `status`, `verified_at?` |
| profile | `account_id!` → account, `display_name`, `phone?`, `birthday?`, `photo?`, `photo_policy!` → policy, `birthday_policy!` → policy, `theme`, `reminders` |
| session | `account_id` → account, `digest!`, `expires_at`, `revoked_at?` |
| challenge | `account_id` → account, `purpose`, `expires_at`, `consumed_at?`, `attempts` |
| totp | `account_id!` → account, `encrypted_secret`, `confirmed_at?`, `last_step?` |
| recovery_code | `account_id` → account, `code_hash`, `consumed_at?` |
| relation | `low_id` → account, `high_id` → account, `sender_id` → account, `state` |
| block | `blocker_id` → account, `blocked_id` → account |
| policy | `owner_id` → account, `visibility` |
| recipient | `policy_id` → policy, `relation_id` → relation |
| preference | `account_id` → account, `policy_id!` → policy, `kind` (COLOR, SIZE, TYPE o STYLE), `value` VARCHAR(200), `position` entero sin signo, `created_at` |
| wishlist | `account_id` → account, `policy_id!` → policy, `title`, `event_date?` |
| wish | `wishlist_id` → wishlist, `title`, `link?`, `fulfilled_at?` |
| image | `wish_id` → wish, `object_key!`, `position` |
| plan | `code!`, `monthly_clp`, `annual_clp`, `list_limit?`, `wish_limit?`, `contact_limit?`, `image_limit` |
| subscription | `account_id!` → account, `plan_id` → plan, `state`, `covered_until?`, `provider_ref?` |
| checkout | `account_id` → account, `idem_key`, `interval_code`, `amount_clp`, `external_ref?`, `settled_at?` |
| payment_event | `checkout_id` → checkout, `provider`, `event_ref`, `payment_ref`, `state`, `processed_at?` |
| report | `reporter_id` → account, `subject_id` → account, `reason` VARCHAR(500), `status` OPEN / REVIEWING / CLOSED, `created_at` |
| audit | `actor_id?` → account, `action`, `target`, `reason?` VARCHAR(500), `request_id`, `created_at` |
| outbox | `account_id` → account, `kind`, `payload`, `dedup_key!`, `sent_at?` |


## Tipos y mapeo

Las FK comparten el tipo BINARY(16) de la PK. Los campos username, email y password_hash usan VARCHAR(50), VARCHAR(254) y VARCHAR(255). El campo de API qr_token se deriva del UUID aleatorio de la cuenta mediante una firma de Django exclusiva para descubrimiento. Se recalcula al consultar. Una rotación de la clave de firma puede invalidar códigos antiguos. Para listas y deseos usar títulos de hasta 150 y 200 caracteres respectivamente y enlaces de hasta 2048. Usar tipos y restricciones de integridad del modelo al preparar las migraciones.

La API expone fulfilled según la presencia de fulfilled_at. El servicio resuelve los identificadores de cuentas de recipients a relaciones aceptadas. Las imágenes se exponen por UUID sin revelar object_key. Los campos de autenticación y referencias internas del proveedor nunca forman parte del perfil público.

## Persistencia de Fase 3

El diccionario anterior describe el objetivo. El catálogo actual incluye features en JSON. subscription añade interval y checkout añade cancelled_at. La columna account.plan queda como dato histórico de alta bajo el nombre initial_plan. El plan efectivo se calcula desde la suscripción y su fecha de cobertura.

payment_event guarda una liquidación verificada por pedido con claves únicas por proveedor y referencia de evento o pago. El registro completo de intentos y los identificadores externos se completarán con el proveedor en la Fase 8.
