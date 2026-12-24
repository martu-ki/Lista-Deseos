# Lista de Deseos

**Versión objetivo 1.0.0 · Siete decisiones aprobadas · Fase 7 · Administración**

Lista de Deseos es una aplicación web para guardar ideas de regalos y compartir preferencias de talla, color, tipo y estilo con familiares y amigos.

Este README describe el comportamiento esperado. En el desarrollo guiado por especificaciones (*Spec-Driven Development*, SDD), cada cambio empieza por definir qué necesita la persona usuaria y cómo comprobar que la solución cumple esa necesidad.

## Inicio rápido · Fase 7

Requiere Git y Docker con Compose v2.24 o posterior, contenedores Linux y el puerto local 8080 libre. Desde la raíz del clon, copia la plantilla una sola vez. Si ya tienes .env, conserva tus valores.

```powershell
Copy-Item .env.example .env
docker compose config --quiet
docker compose up --build --wait
```

En Linux y macOS usa `cp .env.example .env` en el primer paso. Abre [la interfaz local](http://localhost:8080). Desde la portada puedes crear una cuenta o iniciar sesión. El [diagnóstico](http://localhost:8080/#diagnostico) sigue disponible. Comprueba [el proceso](http://localhost:8080/health/live) y [la conexión](http://localhost:8080/health/ready) por separado.

| Acción | Comando |
| --- | --- |
| Consultar estado | `docker compose ps` |
| Diagnosticar arranque | `docker compose logs --tail=100 db backend frontend gateway` |
| Probar interfaz | `docker compose exec frontend npm test` |
| Probar diagnóstico de Django | `docker compose exec backend pytest -q tests/test_health.py` |
| Detener y conservar datos | `docker compose down` |

Para enviar correo real configura EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend, EMAIL_HOST, EMAIL_PORT, EMAIL_HOST_USER, EMAIL_HOST_PASSWORD, DEFAULT_FROM_EMAIL y PUBLIC_ORIGIN en .env. El envío SMTP usa STARTTLS. Reinicia Compose después de cambiar el entorno. Usa una clave DJANGO_SECRET_KEY privada y estable. Con la plantilla de desarrollo se genera una clave en backend/.env.django-key. Si la pierdes, no podrás descifrar los factores existentes. Mantén los mensajes y claves fuera de Git.

Nginx publica solo el puerto de loopback. MySQL 8.4 conserva datos en mysql_data. Django aplica migraciones al iniciar. Los cambios de código en backend y frontend/src se recargan automáticamente. Reconstruye al cambiar dependencias.

### Probar el registro y el doble factor

1. Elige **Empezar gratis**, escribe usuario, correo y una contraseña de al menos 12 caracteres. El registro público siempre crea un cliente GRATIS.
2. En desarrollo los mensajes se guardan en la carpeta `.local-mail` de la raíz del repositorio. Abre el último archivo .log con un editor de texto, copia la URL completa que contiene `/#verify=` y pulsa **Confirmar correo** en el navegador. El enlace dura 24 horas y solo funciona una vez. También puedes solicitar otro desde el inicio de sesión.
3. Inicia sesión y entra en **Mi cuenta → Seguridad**. Para activar el doble factor confirma la contraseña, escanea el QR con tu autenticador e introduce el código. Guarda los diez códigos de recuperación fuera del equipo. Al cambiar de factor se cierran las sesiones previas. Espera un código nuevo antes de iniciar sesión.
4. Comprueba las sesiones abiertas o cierra la sesión. Los administradores se crean exclusivamente con `docker compose exec backend python manage.py create_admin`. Deben verificar el correo y configurar TOTP antes de acceder. Los cobros reales pertenecen a una fase posterior.

[Flujo de identidad](specs/001-authentication/spec.md) · [Protección de cuentas](specs/008-security/spec.md) · [Pruebas de API](backend/tests/test_accounts.py) · [Pruebas de interfaz](frontend/src/App.test.tsx)

### Administración · Fase 7

El registro web siempre crea clientes. Para crear una cuenta de administración separada, un operador autorizado debe ejecutar el siguiente comando desde la raíz con los servicios activos.

```sh
docker compose exec backend python manage.py create_admin
```

El comando solicita usuario, correo y contraseña sin poner la contraseña en la línea de comandos. Verifica el correo, inicia sesión y vincula una aplicación TOTP. Conserva los códigos de recuperación en privado. Vuelve a entrar con la contraseña y un código nuevo. El [panel](http://localhost:8080/#admin) también se abre desde Mi cuenta → Administración.

| Vista | Acciones disponibles |
| --- | --- |
| Resumen | Consultar clientes, suscripciones PREMIUM con cobertura vigente y reportes sin cerrar. |
| Usuarios | Buscar por @usuario o UUID y filtrar por estado. Suspender con motivo o confirmar la reactivación. |
| Suscripciones | Consultar plan, estado, intervalo y fin de cobertura sin acceso al cobro ni al contenido de la cuenta. |
| Reportes | Revisar el motivo, consultar la cuenta señalada y pasar el reporte a revisión o cerrarlo. |
| Auditoría | Consultar acciones, actor, recurso, fecha y motivo de suspensión. El panel no permite editar ni borrar registros. |

Solo se gestionan cuentas de cliente. Suspender invalida las sesiones y desafíos abiertos. Reactivar requiere un nuevo inicio de sesión y no confirma un correo pendiente. Ninguna de las dos acciones modifica el plan. Las cuentas administrativas, credenciales, direcciones de correo y contenidos privados quedan fuera del directorio.

Como cliente, usa **Contactos → Reportar** en la ficha de un usuario o en un resultado de búsqueda. Describe el incidente sin incluir secretos ni datos personales. La administración recibe el motivo y el ID de la cuenta señalada. Reportar y bloquear son acciones independientes.

[Especificación 007](specs/007-administration/spec.md) · [Permisos](docs/decisions/ADR-002-roles.md) · [Autenticación](docs/decisions/ADR-004-authentication.md) · [Pruebas](specs/007-administration/tasks.md)

### Preferencias de regalo · Fase 6

Abre [Mi cuenta → Preferencias](http://localhost:8080/#preferencias) como cliente. Puedes guardar varios colores, tallas, tipos de regalo y estilos. Cada valor admite hasta 200 caracteres y tiene su propia visibilidad.

| Opción | Quién puede verlo |
| --- | --- |
| Solo yo | Tú. Es la opción inicial de cada talla. |
| Mis contactos | Tus contactos aceptados. Es la opción inicial de colores, tipos y estilos. |
| Elegir contactos | Solo las personas que marques entre tus contactos aceptados. |

Por ejemplo, guarda «Camiseta M» para Ana y «Calzado 40» solo para ti. Pulsa **Guardar preferencias**. Los espacios vacíos no se guardan. Puedes quitar valores o descartar los cambios antes de guardarlos.

En **Contactos → Ver preferencias** aparecen únicamente los datos que esa persona comparte contigo. Al eliminar o bloquear el vínculo se pierde el acceso. Las selecciones individuales no se restauran automáticamente al volver a aceptar a la persona. Los permisos de las listas se gestionan aparte.

[Especificación 005](specs/005-preferences/spec.md) · [ADR-003](docs/decisions/ADR-003-privacy.md) · [Pruebas y trazabilidad](specs/005-preferences/tasks.md)

### Contactos · Fase 5

1. Inicia sesión como cliente y abre [Mi cuenta → Contactos](http://localhost:8080/#contactos). Busca el nombre de usuario completo, con o sin @.
2. También puedes abrir **Mi QR** y guardar el código como PNG. La otra persona debe entrar en **Escanear QR** desde la misma instalación. Puede abrir la cámara con permiso o elegir una imagen. La lectura se hace en el navegador. Para la cámara utiliza HTTPS o localhost.
3. Comprueba el nombre y pulsa **Enviar solicitud**. El destinatario puede **Aceptar** o **Rechazar** en **Recibidas**. El remitente puede retirar la solicitud en **Enviadas**. Pulsa **Actualizar** para ver los cambios de otra persona.
4. Tras la aceptación, abre **Ver listas** y elige una lista autorizada. Cada titular decide a quién da acceso desde **Mis listas**. El contacto no obtiene acceso a las listas privadas, correo o teléfono.
5. **Eliminar** revoca el vínculo de ambas personas. **Bloquear** impide nuevas solicitudes y también está disponible en el resultado de búsqueda. Desde **Bloqueados** puedes desbloquear sin restaurar la amistad. Una nueva aceptación vuelve a dar acceso a lo compartido con todos los contactos. Los permisos individuales anteriores deben asignarse de nuevo.

El QR identifica la cuenta y no sirve para iniciar sesión. El límite de 15 contactos de GRATIS se comprueba para ambas partes al aceptar. Las solicitudes pendientes no consumen cupo.

[Especificación 004](specs/004-contacts/spec.md) · [Decisiones de privacidad](docs/decisions/ADR-003-privacy.md) · [Pruebas](specs/004-contacts/tasks.md)

### Mis listas · Fase 4

Inicia sesión como cliente y abre [Mis listas](http://localhost:8080/#listas) en Mi cuenta. Crea una lista y revisa quién podrá verla. **Mis contactos** es la opción inicial de ADR-003. Puedes cambiarla a **Solo yo** o elegir contactos aceptados.

Añade un deseo, escribe su nombre y, si quieres, pega un enlace HTTPS. Tras guardarlo puedes adjuntar fotos JPG, PNG o WebP de hasta 5 MB. Al borrar una lista se eliminan también sus deseos y fotos. Si alcanzas el límite, puedes revisar tu plan o quitar un elemento.

Con PREMIUM puedes poner fecha a un evento y marcar deseos como cumplidos. El historial del selector reúne los cumplidos que conservas en tus listas. Marcar un deseo como cumplido mantiene su espacio en la lista.

### Planes y suscripciones · Fase 3

Compara los [planes](http://localhost:8080/#planes). Tras iniciar sesión como cliente, abre [Mi plan](http://localhost:8080/#suscripcion) para ver el consumo, solicitar PREMIUM o cancelar. Los contadores de deseos e imágenes muestran el máximo en una lista o un deseo.

| Plan | Precio CLP | Listas | Contactos | Deseos por lista | Imágenes por deseo |
| --- | --- | --- | --- | --- | --- |
| GRATIS | $0 | 1 | 15 | 20 | 1 |
| PREMIUM | $1.990 al mes o $19.900 al año | Sin límite | Sin límite | Sin límite | 5 |

El registro asigna GRATIS con seguridad completa. Una solicitud pendiente puede anularse. PREMIUM requiere confirmación interna y conserva la cobertura pagada tras cancelar hasta su vencimiento. Al volver a GRATIS se conservan los datos y se bloquean las altas que excedan cada límite.

La Fase 3 funciona sin cobros reales. Para probar una activación en desarrollo con DJANGO_DEBUG=1, sustituye UUID por el identificador de la solicitud ficticia y ejecuta `docker compose exec -e ALLOW_TEST_PAYMENTS=1 backend python manage.py confirm_demo_payment UUID`. Pulsa **Actualizar** en Mi plan. La pasarela y las funciones avanzadas quedan para una fase posterior.

Si el registro indica que no pudo conectar, comprueba que el servidor esté en marcha y abre [Crear cuenta](http://localhost:8080/#registro) desde el puerto 8080.

### Mi cuenta · Fase 2

- [Perfil personal](http://localhost:8080/#cuenta). Edita el nombre público, el usuario, el teléfono y la fecha de nacimiento. Deja los campos opcionales vacíos para borrarlos. El correo verificado se conserva como identificador de acceso.
- **Foto de perfil**. Elige una imagen fija JPG, PNG o WebP de hasta 5 MiB y 16 megapíxeles, revisa la vista previa y pulsa **Guardar foto**. Para quitarla, confirma la eliminación. La fotografía se guarda aparte del formulario de datos.
- [Privacidad](http://localhost:8080/#privacidad). Cada cliente puede elegir por separado quién ve su foto y su fecha de nacimiento. Inicialmente la foto se comparte con contactos aceptados y la fecha es privada. El teléfono y el correo siempre son privados. La selección individual solo se habilita con contactos aceptados. La creación de vínculos se implementará en 004.
- [Seguridad](http://localhost:8080/#seguridad). Introduce tu contraseña actual y confirma la nueva. Se cierran todas las sesiones, se invalidan desafíos pendientes y se envía un aviso por el canal configurado. Tu segundo factor sigue activo si ya lo tenías configurado.

Las imágenes de desarrollo se guardan en `backend/.private-media`, fuera del contenido estático y de Git. Incluir esta carpeta en las copias de seguridad junto con MySQL. No publicarla directamente. La aplicación verifica permisos en cada solicitud de imagen.

[Especificación 002](specs/002-user-profile/spec.md) · [Plan y contratos](specs/002-user-profile/plan.md) · [Evidencias](specs/002-user-profile/tasks.md)

### Variables de desarrollo

- [Plantilla](.env.example) con valores públicos de prueba. .env se excluye de Git. Sustituye los valores por secretos propios para cualquier entorno compartido. Esta configuración HTTP con depuración es solo local.
- DJANGO_SECRET_KEY, DJANGO_DEBUG y DJANGO_ALLOWED_HOSTS controlan la clave, la depuración y los nombres aceptados. MYSQL_DATABASE, MYSQL_USER y MYSQL_PASSWORD configuran el acceso de Django al servicio db. MYSQL_ROOT_PASSWORD solo llega al contenedor MySQL.
- MySQL lee las credenciales de inicialización al crear el volumen. Cambiar el archivo después requiere sincronizar las credenciales en la base existente. No elimines el volumen si quieres conservar los datos.

[Especificación 000](specs/000-foundation/spec.md) · [Plan](specs/000-foundation/plan.md) · [Evidencia y tareas](specs/000-foundation/tasks.md) · [Integración continua](.github/workflows/ci.yml)

## Alcance y actores

- **Visitante** — Puede conocer el servicio, comparar los planes, registrarse e iniciar sesión.
- **Cliente** — Gestiona su perfil, su lista de deseos, sus preferencias y sus contactos.
- **Administrador** — Gestiona cuentas, suscripciones, reportes y auditoría con permisos limitados y TOTP obligatorio.

El **rol** determina qué acciones puede realizar una cuenta. El **plan** determina qué prestaciones incluye. GRATIS y PREMIUM son planes de cliente.

## Requisitos y criterios de aceptación

Cada fila identifica un requisito y un escenario de prueba. La última columna indica el resultado observable que debe comprobarse.

| ID | Requisito | Dado que… | Cuando… | Entonces… |
| --- | --- | --- | --- | --- |
| RF-01 | Presentar el servicio | Una persona visita el sitio sin iniciar sesión | Abre la portada | Ve para qué sirve la aplicación, los planes GRATIS y PREMIUM y los accesos al registro e inicio de sesión. |
| RF-02 | Registrar una cuenta | Una persona aún no tiene cuenta | Completa el registro con datos válidos | Se crea su cuenta de cliente y puede iniciar sesión. |
| RF-03 | Autenticar por rol | Existe una cuenta de cliente o administrador | Su titular completa la autenticación | El sistema reconoce el rol asignado y aplica sus permisos. |
| RF-04 | Editar el perfil | Un cliente ha iniciado sesión | Modifica sus datos personales y guarda los cambios | Al volver a abrir el perfil, ve los datos actualizados. |
| RF-05 | Cambiar la contraseña | Un cliente ha cambiado su contraseña | Cierra sesión e intenta acceder con ambas contraseñas por separado | La anterior se rechaza y la nueva permite continuar el acceso. |
| RF-06 | Guardar deseos | Un cliente está en su lista | Añade «Auriculares» y vuelve a abrir la lista | «Auriculares» aparece en la lista asociada a su perfil. |
| RF-07 | Guardar preferencias | Un cliente abre sus preferencias | Guarda color azul, talla M, tipo camiseta y estilo casual | Al volver a la pantalla, encuentra los cuatro valores guardados. |
| RF-08 | Agregar por nombre | Un cliente conoce el identificador de otra persona | Introduce `@nombre_usuario` y completa el proceso de vinculación | La cuenta correspondiente aparece en su lista de contactos. |
| RF-09 | Agregar por QR | Una persona comparte su código QR | Otro cliente lo escanea y completa la vinculación | Se añade la misma cuenta que se identificaría por su nombre de usuario. |
| RF-10 | Consultar preferencias | Ana ha autorizado a Luis como contacto | Luis abre las preferencias de Ana | Puede consultar las preferencias que Ana ha compartido con él. |
| RF-11 | Cerrar sesión | Un cliente ha iniciado sesión | Cierra sesión e intenta volver a su perfil | El sistema solicita autenticación antes de mostrar los datos. |

### Escenarios de seguridad

| ID | Requisitos relacionados | Prueba de aceptación |
| --- | --- | --- |
| SEG-01 | RF-03, RF-04 | Si un cliente intenta modificar el perfil de otra persona mediante una petición directa al backend, el servidor rechaza el cambio y conserva los datos originales. |
| SEG-02 | RF-08 a RF-10 | Si Luis conoce el identificador de Ana pero carece de autorización, al solicitar sus preferencias no recibe datos privados. |
| SEG-03 | RF-03 | Cuando la cuenta requiere segundo factor, introducir solo la contraseña correcta no da acceso. El acceso se concede al validar también el segundo factor. |
| SEG-04 | RF-11 | Si se reutiliza la sesión cerrada para solicitar el perfil al servidor, la petición se rechaza. |

## Arquitectura técnica aprobada

La versión 1.0 usa un **monolito modular**. El navegador y la API comparten origen. Los ocho módulos de Django usan la misma base de datos para comprobar permisos y cuotas dentro de cada transacción.

| Decisión | Alcance | Documentación |
| --- | --- | --- |
| [ADR-005](docs/decisions/ADR-005-architecture.md) | React, TypeScript, Vite y React Router. Python 3.13, Django 5.2 LTS y Django REST Framework | [Arquitectura y despliegue](docs/architecture/README.md) |
| [ADR-006](docs/decisions/ADR-006-data-model.md) | MySQL 8.4 LTS, InnoDB y 21 tablas y 29 relaciones | [Diagrama ER](docs/database/er-model.md) · [Diccionario](docs/database/data-dictionary.md) |
| [ADR-007](docs/decisions/ADR-007-api-security.md) | API REST bajo `/api/v1`, sesiones, CSRF y TOTP | [64 operaciones](docs/api/README.md) · [OpenAPI 3.1](docs/api/openapi.json) · [Errores](docs/api/error-codes.md) |

Para seguir un requisito desde el caso de aceptación hasta la prueba, abre el plan del módulo y consulta las operaciones y tablas asociadas. A los módulos 001, 002, 007 y 008 se suman el catálogo, consulta de suscripción, solicitudes y cancelación de 006, las 14 operaciones de 003, las 6 de 004 y las 3 de 005. Las 64 operaciones del catálogo incluyen las fases futuras.

### Pantallas y acciones

| Vista o acción | Función | Requisitos |
| --- | --- | --- |
| `landing` | Presentación y comparación de planes | RF-01 |
| Registro y `login` | Creación de cuenta e inicio de sesión | RF-02, RF-03 |
| `home` | Acceso a las secciones disponibles según el rol | RF-03 |
| `profile` | Datos personales y contraseña | RF-04, RF-05 |
| `wish_list` | Lista personal de deseos | RF-06 |
| `user_preferences` | Preferencias personales | RF-07 |
| `friends_list` | Vinculación y consulta de contactos | RF-08 a RF-10 |
| `logout` | Cierre de sesión | RF-11 |

## Decisiones de producto aprobadas

| Registro de decisión | Acuerdo | Reglas | Caso clave |
| --- | --- | --- | --- |
| [D-01 · Planes y pagos](docs/decisions/ADR-001-pricing.md) | Modelo freemium. | RN-01 a RN-06 | CA-01 |
| [D-02 · Roles y administración](docs/decisions/ADR-002-roles.md) | Aplicar control de acceso por roles (RBAC) y mínimo privilegio. | RN-07 a RN-12 | CA-02 |
| [D-03 · Contactos y privacidad](docs/decisions/ADR-003-privacy.md) | La solicitud expresa el consentimiento del remitente y la aceptación el del destinatario. | RN-13 a RN-20 | CA-03 |
| [D-04 · Autenticación y recuperación](docs/decisions/ADR-004-authentication.md) | Correo verificado y contraseña para todos. TOTP obligatorio para administradores y opcional para clientes. | RN-21 a RN-28 | CA-04 |

PREMIUM cuesta **$1.990 CLP al mes o $19.900 CLP al año**. GRATIS permite una lista, 20 deseos, 15 contactos y una imagen por deseo. PREMIUM admite cinco imágenes por deseo y elimina los límites de listas, deseos y contactos. [Comparar todas las prestaciones](docs/decisions/ADR-001-pricing.md).

## Documentación SDD

Cada especificación define el comportamiento esperado. Los planes aplican las decisiones aprobadas. Las tareas y las pruebas permanecen pendientes hasta contar con evidencia.

| Especificación | Requisitos | Implementación |
| --- | --- | --- |
| [001 · Autenticación](specs/001-authentication/spec.md) | RF-02, RF-03, RF-11, SEG-03, SEG-04 | [Plan](specs/001-authentication/plan.md) · [Tareas](specs/001-authentication/tasks.md) |
| [002 · Perfil personal](specs/002-user-profile/spec.md) | RF-04, RF-05, SEG-01 | [Plan](specs/002-user-profile/plan.md) · [Tareas](specs/002-user-profile/tasks.md) |
| [003 · Listas de deseos](specs/003-wish-list/spec.md) | RF-06 | [Plan](specs/003-wish-list/plan.md) · [Tareas](specs/003-wish-list/tasks.md) |
| [004 · Contactos](specs/004-contacts/spec.md) | RF-08, RF-09, RF-10, SEG-02 | [Plan](specs/004-contacts/plan.md) · [Tareas](specs/004-contacts/tasks.md) |
| [005 · Preferencias](specs/005-preferences/spec.md) | RF-07, RF-10, SEG-02 | [Plan](specs/005-preferences/plan.md) · [Tareas](specs/005-preferences/tasks.md) |
| [006 · Planes y suscripciones](specs/006-subscriptions/spec.md) | RF-01, RF-06 | [Plan](specs/006-subscriptions/plan.md) · [Tareas](specs/006-subscriptions/tasks.md) |
| [007 · Administración](specs/007-administration/spec.md) | RF-03, SEG-01 | [Plan](specs/007-administration/plan.md) · [Tareas](specs/007-administration/tasks.md) |
| [008 · Seguridad y recuperación](specs/008-security/spec.md) | SEG-01 a SEG-04, RF-03, RF-05 | [Plan](specs/008-security/plan.md) · [Tareas](specs/008-security/tasks.md) |

[Arquitectura](docs/architecture/README.md) · [Frontend](frontend/README.md) · [Backend](backend/README.md) · [Pruebas](tests/README.md)

## Cómo desarrollar un cambio con SDD

1. **Especificar.** Describir la necesidad, asignar un ID estable y escribir un escenario de aceptación. Añadir un caso de error o acceso denegado cuando corresponda.
2. **Aclarar.** Resolver las decisiones que afecten al cambio y trasladar las respuestas a los requisitos. Conservar los ID para mantener el historial.
3. **Planificar.** Identificar las pantallas, operaciones del backend y datos afectados. Dividir el trabajo en tareas vinculadas al ID.
4. **Implementar y verificar.** Preparar las pruebas a partir de los escenarios, implementar el cambio y ejecutar las pruebas relacionadas.
5. **Revisar.** Incluir en la solicitud de cambios los ID cubiertos, los resultados de las pruebas y cualquier decisión pendiente que limite el alcance.

Por ejemplo, al implementar RF-09, comprobar que el QR identifica la cuenta y que la lectura de preferencias sigue bloqueada hasta la aceptación del vínculo y la comprobación de visibilidad (D-03, SEG-02).

Un requisito se considera completado cuando su comportamiento coincide con la especificación, se han resuelto las decisiones que lo condicionan y existen resultados de prueba que demuestran el cumplimiento de sus criterios.
