# 000 · Entorno reproducible

[Plan](plan.md) · [Tareas](tasks.md) · [Arquitectura](../../docs/architecture/README.md)

Como integrante del equipo quiero levantar la base técnica desde un clon limpio y detectar si falla la interfaz, la API o MySQL. ADR-005 a ADR-007. Esta entrega no implementa los flujos RF-01 a RF-11.

| Caso | Condición y acción | Resultado verificable |
| --- | --- | --- |
| 000-1 | Copiar .env.example y ejecutar Compose | MySQL inicia antes de migrar y la web queda disponible en localhost:8080 |
| 000-2 | Abrir la portada | React consulta /health/ready y muestra disponibilidad o un aviso con reintento |
| 000-3 | Consultar disponibilidad con y sin conexión a MySQL | HTTP 200 o 503 sin exponer credenciales. /health/live sigue en 200 |
| 000-4 | Reiniciar sin eliminar volúmenes | Se conserva el historial de migraciones y no se repiten cambios |
| 000-5 | Abrir una PR o subir cambios a main | CI comprueba locks, estilo, pruebas, compilación, migraciones, contrato y arranque |
| 000-6 | Omitir credenciales requeridas | La configuración falla sin recurrir a secretos incrustados |
