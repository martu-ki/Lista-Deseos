# Tareas y evidencia · 000

[Casos](spec.md) · [Plan](plan.md) · [Ejecuciones de CI](https://github.com/martu-ki/Lista-Deseos/actions/workflows/ci.yml)

- [x] 000-1 · Definir los cuatro servicios, la migración inicial y las dependencias de arranque en [Compose](../../compose.yaml).
- [x] 000-2 · Comprobar recuperación tras un 503 con [Vitest](../../frontend/src/Status.test.tsx). Compilación y lint locales satisfactorios.
- [x] 000-3 y 000-6 · Ejecutar [tres pruebas Django](../../backend/tests/test_health.py) de diagnóstico y variable obligatoria. Pasan junto con system check, Ruff y OpenAPI.
- [x] 000-4 · Automatizar la comparación del instante de la migración tras reiniciar MySQL en [la prueba de integración](../../tests/smoke.sh).
- [x] 000-5 · Definir [GitHub Actions](../../.github/workflows/ci.yml) para PR, main y ejecución manual.

La evidencia de ejecución con MySQL real para 000-1, 000-3 y 000-4 es el resultado del paso de recuperación en CI. La validación integral requiere una ejecución verde del flujo completo.
