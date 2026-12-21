# 002 · Tareas y verificación

[Casos](spec.md) · [Plan](plan.md) · [Catálogo REST](../../docs/api/README.md#002) · [CI](https://github.com/martu-ki/Lista-Deseos/actions/workflows/ci.yml)

- [x] Migrar perfiles, visibilidad y relaciones en MySQL.
- [x] Integrar el perfil con la sesión de 001 y la revocación de 008.
- [x] Implementar perfil, foto, privacidad y contraseña en React.
- [x] Actualizar el contrato OpenAPI y las pruebas.

| Casos | Operaciones | Evidencia automatizada |
| --- | --- | --- |
| 002-1, 002-2 y 002-7 | get_me, put_me, get_users_userId | test_edit y formulario de datos |
| 002-3 y 002-8 | post_me_password | test_password, test_keep_factor y confirmación en la interfaz |
| 002-4 | post_me_photo, delete_me_photo, get_users_userId_photo | test_photo y envío multipart |
| 002-5 y 002-6 | get_me_audience, put_me_photo_access, put_me_birthday_access | test_audience y selector sin contactos |

[Pruebas de Django](../../backend/tests/test_profiles.py) · [Pruebas de React](../../frontend/src/Profile.test.tsx)

Se verificó en el navegador de pruebas que el nombre público y la visibilidad de la foto para un contacto concreto persisten tras recargar. El escenario utiliza dos cuentas ficticias en MySQL aislado.
