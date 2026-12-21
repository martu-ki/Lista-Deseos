# 001 · Autenticación · Tareas

[Índice](../../README.md) · [Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

- [x] Revisar RF-02, RF-03, RF-11, SEG-03, SEG-04 y verificar la cobertura de los contratos de API.
- [x] Modelar y migrar los datos de cuenta, correo verificado, rol y sesiones.
- [x] Validar estado y credenciales antes del desafío de 008.
- [x] Implementar en React la siguiente funcionalidad: registro, login y cierre de sesiones.

## Pruebas y evidencias

- [x] 001-1 · RN-07 cuando se pide rol administrador en el registro público → solo puede crearse un cliente GRATIS.
- [x] 001-2 · RF-03 con correo sin verificar o cuenta suspendida → denegar acceso protegido.
- [x] 001-3 · SEG-04 al reutilizar una sesión cerrada → denegar la consulta del perfil.
- [x] Adjuntar resultados por caso y revisar la trazabilidad con los ADR.

- [ ] Validar las respuestas y los permisos del módulo [001](../../docs/api/README.md#001) frente a OpenAPI y adjuntar evidencia.

[Pruebas con MySQL](../../backend/tests/test_accounts.py) · [Interfaz](../../frontend/src/App.test.tsx) · [Ejecuciones](https://github.com/martu-ki/Lista-Deseos/actions/workflows/ci.yml)
