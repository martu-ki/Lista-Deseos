# Plan 000

[Especificación](spec.md) · [Tareas](tasks.md)

Usar Docker Compose con Nginx como única entrada local, Vite con recarga en caliente y Django con runserver. Mantener /health fuera de /api/v1 para separar diagnóstico operativo de contratos del producto. El usuario personalizado debe existir antes de la primera migración. La autenticación funcional corresponde a 001 y 008.

Validar primero cada componente. En CI levantar el conjunto real con MySQL 8.4, ejecutar pruebas y migraciones, simular caída y restauración, comprobar persistencia y destruir solo el entorno efímero del runner.
