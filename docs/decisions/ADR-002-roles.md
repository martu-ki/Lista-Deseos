# ADR-002 · Roles y administración

**D-02 · Aprobada (ACCEPTED)** · [Índice](../../README.md)

## Contexto y alternativas

Soporte necesita gestionar cuentas e incidencias. Se descarta conceder acceso general a los contenidos personales.

## Decisión

Aplicar control de acceso por roles (RBAC) y mínimo privilegio. Separar las cuentas de administración de las de cliente.

## Alcance y consecuencias

| Operación | Cliente | Administrador |
| --- | --- | --- |
| Gestionar el perfil propio | Sí | Sí |
| Gestionar deseos y contactos propios | Sí | No |
| Consultar suscripciones | Solo la propia | Estados de suscripción |
| Listar usuarios, consultar estados, suspender y reactivar | No | Sí |
| Gestionar reportes, consultar estadísticas y auditoría | No | Sí |
| Leer contraseñas, deseos o preferencias privados de terceros | No | No |
| Borrar auditoría o elevar sus propios privilegios | No | No |

Se requieren las vistas `admin_dashboard`, `admin_users`, `admin_subscriptions`, `admin_reports` y `admin_audit_logs`. Cada modificación administrativa debe poder atribuirse a una cuenta.

## Reglas de negocio

- **RN-07** El registro público solo crea clientes.
- **RN-08** Las cuentas administrativas se crean por un proceso interno autorizado.
- **RN-09** Se registra toda modificación administrativa con actor, acción, recurso y fecha.
- **RN-10** Suspender una cuenta exige un motivo.
- **RN-11** El backend verifica permisos en cada operación protegida.
- **RN-12** El administrador solo recibe datos necesarios para sus funciones.
