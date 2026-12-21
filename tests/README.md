# Pruebas de aceptación

Los casos se definen en las [especificaciones](../README.md). Al automatizarlos, conservar el identificador del módulo y caso en el nombre de la prueba.

| Caso de ejemplo | Precondición | Acción | Resultado esperado |
| --- | --- | --- | --- |
| 003-1 · CA-01 | GRATIS con 20 deseos | Agregar otro | Se conservan los 20 y se ofrece PREMIUM |

Registrar versión, entorno, resultado observado y evidencia por caso. Marcar la tarea correspondiente solo tras comprobar el resultado.

## Fase 0

El [flujo CI](../.github/workflows/ci.yml) ejecuta smoke.sh en un proyecto Compose efímero. La prueba detiene MySQL, comprueba 503 en disponibilidad y 200 en vida, vuelve a iniciarlo y verifica que la migración se conservó. No ejecutar en entornos compartidos.
