# Arquitectura técnica · Versión 1.0

[Índice](../../README.md) · [Modelo MySQL](../database/er-model.md) · [API REST](../api/README.md)

[ADR-005](../decisions/ADR-005-architecture.md) · [ADR-006](../decisions/ADR-006-data-model.md) · [ADR-007](../decisions/ADR-007-api-security.md)

## Componentes y despliegue

- **Frontend**. React, TypeScript, Vite, React Router en modo Data, Tailwind CSS, shadcn/ui y React Hook Form. Organizar por funcionalidad en src/features y compartir componentes, rutas y tipos generados desde OpenAPI.
- **Backend**. Python 3.13, Django 5.2 LTS, Django REST Framework y Django ORM. Organizar apps por módulo. Las vistas coordinan solicitudes, los serializadores validan, las políticas autorizan, los servicios gestionan transacciones y los selectores filtran consultas.
- **Infraestructura**. Docker Compose para desarrollo. Nginx sirve archivos estáticos y dirige /api/v1 a Gunicorn. El worker procesa notificaciones en MySQL. Los archivos privados requieren autorización incluso si se conoce su URL. Mantener entornos y secretos separados.
- **Calidad**. GitHub Actions ejecutará Ruff, ESLint, Prettier, validación del contrato y las pruebas indicadas abajo. Revisar el procedimiento operativo en [ADR-005](../decisions/ADR-005-architecture.md).

## Trazabilidad y entrega SDD

| Módulo | Reglas y casos | Prueba de integración previa a completar la tarea |
| --- | --- | --- |
| 001 Autenticación | RF-02, RF-03, RF-11, SEG-04 | Reutilizar sesión cerrada devuelve 401 |
| 002 Perfil | RF-04, RF-05, SEG-01 | Un cambio de contraseña invalida las sesiones anteriores |
| 003 Listas | RF-06, CA-01 | Dos escrituras concurrentes respetan el máximo de 20 |
| 004 Contactos | RF-08 a RF-10, CA-03 | Tras eliminar contacto, consultar por enlace devuelve 404 |
| 005 Preferencias | RF-07, SEG-02 | Una talla privada se omite incluso con vínculo aceptado |
| 006 Planes | RF-01, RN-01 a RN-06 | Repetir un pago confirmado acredita un solo período |
| 007 Administración | CA-02, RN-07 a RN-12 | Cliente recibe 403 y queda registro del intento |
| 008 Seguridad | CA-04, RN-21 a RN-28 | Segundo factor incorrecto no crea sesión y el código de recuperación no se reutiliza |

**Orden recomendado**. Primero 001, 008 y 002 con sesión y perfil. Después catálogo y cuotas de 006, 003, 004 y 005. Finalmente pagos, beneficios avanzados y 007. Aplicar permisos y auditoría desde la primera entrega.

**Criterio de cierre**. Revisar spec.md y escenarios antes de cambiar contratos. En plan.md indicar operación, migración y política. En tasks.md asociar pruebas y evidencia. En CI validar OpenAPI, detectar cambios incompatibles, regenerar tipos, ejecutar pytest-django con MySQL real, Vitest con Testing Library y flujos Playwright por rol. Probar migraciones y restauración en un entorno aislado antes de publicar. Una ruptura del contrato estable exige nueva versión.

## Referencias técnicas

[React Router](https://reactrouter.com/start/data/installation) · [Django y MySQL](https://docs.djangoproject.com/en/5.2/ref/databases/) · [Sesiones y CSRF en DRF](https://www.django-rest-framework.org/api-guide/authentication/) · [Bloqueos en InnoDB](https://dev.mysql.com/doc/refman/8.4/en/innodb-locking-reads.html) · [OpenAPI 3.1](https://spec.openapis.org/oas/v3.1.0.html)
