# ADR-005 · Arquitectura de aplicación

**Aprobada (ACCEPTED)** · [Arquitectura](../architecture/README.md) · [Índice](../../README.md)

## Contexto

Las cuotas y los contactos requieren transacciones entre módulos. Se descarta dividir el MVP en microservicios.

## Decisión y consecuencias

```mermaid
flowchart LR
  U[Navegador] -->|HTTPS| R[Proxy inverso]
  R -->|archivos estáticos| F[React y React Router]
  R -->|/api/v1| A[Django REST Framework]
  A --> D[(MySQL InnoDB)]
  A --> S[Almacenamiento privado de imágenes]
  W[Worker de Django] --> D
  W --> M[Correo]
  A --> P[Adaptador de pagos]
  P -->|evento firmado| A
```

- **Interfaz**. React y TypeScript con React Router en modo Data y Vite. Rutas públicas para portada, registro y acceso. Rutas protegidas para inicio, perfil, listas, contactos, preferencias, suscripción y administración. Generar tipos con openapi-typescript, cargar por ruta y revalidar al mutar. React Hook Form para formularios. Evitar guardar datos compartidos en almacenamiento persistente. Al cerrar sesión, limpiar el estado en memoria. Pre-renderizar la portada si la captación orgánica lo exige.
- **Servidor**. Python 3.13, Django 5.2 LTS y Django REST Framework. Un proyecto con ocho aplicaciones alineadas con specs. Definir usuario personalizado antes de la primera migración. Serializadores para validar entradas y limitar salidas, servicios para operaciones transaccionales y políticas reutilizables para lecturas. Usar el ORM y migraciones de Django. Comparar el esquema generado con drf-spectacular contra el contrato revisado.
- **Motivo**. El monolito permite compartir transacciones entre contactos, cuotas y permisos. Evita desplegar ocho servicios para el MVP. El coste es coordinar migraciones y despliegues. Evaluar separar el procesamiento de imágenes si la carga afecta al API. Django aporta gestión de cuentas y migraciones. La administración funcional usa vistas específicas para respetar ADR-002.
- **Operación**. Desplegar frontend estático, API con Gunicorn y worker como procesos separados. El worker procesa la bandeja transaccional de MySQL con reintentos acotados y registro de fallos. Ejecutar un trabajo diario para cumpleaños autorizados. Objetos privados para imágenes y lectura a través del backend. Separar ambientes, secretos y credenciales. Automatizar copia y restauración de prueba de MySQL y objetos. Medir latencia, errores por ruta, retraso del worker y fallos de confirmación de pagos por request_id.
