# Lista de Deseos

**Versión objetivo 1.0.0 · Especificación en borrador**

Lista de Deseos es una aplicación web para guardar ideas de regalos y compartir preferencias de talla, color, tipo y estilo con familiares y amigos.

Este README describe el comportamiento esperado. En el desarrollo guiado por especificaciones (*Spec-Driven Development*, SDD), cada cambio empieza por definir qué necesita la persona usuaria y cómo comprobar que la solución cumple esa necesidad.

## Alcance y actores

- **Visitante** — Puede conocer el servicio, comparar los planes, registrarse e iniciar sesión.
- **Cliente** — Gestiona su perfil, su lista de deseos, sus preferencias y sus contactos.
- **Administrador** — Es un rol diferenciado. Sus permisos concretos quedan pendientes de definición (D-02).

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

### Escenarios de seguridad propuestos

Estos criterios concretan la propuesta de arquitectura de seguridad. Deben revisarse al definir los permisos y la privacidad.

| ID | Requisitos relacionados | Prueba de aceptación |
| --- | --- | --- |
| SEG-01 | RF-03, RF-04 | Si un cliente intenta modificar el perfil de otra persona mediante una petición directa al backend, el servidor rechaza el cambio y conserva los datos originales. |
| SEG-02 | RF-08 a RF-10 | Si Luis conoce el identificador de Ana pero carece de autorización, al solicitar sus preferencias no recibe datos privados. |
| SEG-03 | RF-03 | Si se habilita el doble factor para una cuenta, introducir solo la contraseña correcta no da acceso. El acceso se concede al validar también el segundo factor. |
| SEG-04 | RF-11 | Si se reutiliza la sesión cerrada para solicitar el perfil al servidor, la petición se rechaza. |

## Diseño técnico previsto

| Componente | Responsabilidad |
| --- | --- |
| React | Mostrar las pantallas y recoger las acciones del usuario. |
| Backend en Python | Autenticar las cuentas, comprobar permisos en cada operación y aplicar las reglas de negocio. |
| MySQL | Conservar cuentas, roles, planes, perfiles, deseos, preferencias y relaciones entre contactos. |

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

## Decisiones pendientes

| ID | Pregunta por resolver | Afecta a |
| --- | --- | --- |
| D-01 | ¿Qué funciones y límites incluye cada plan? ¿Cuánto cuesta PREMIUM y cómo se gestiona el pago? | RF-01 y prestaciones por plan |
| D-02 | ¿Qué operaciones y datos puede consultar o modificar el administrador? | RF-03, SEG-01 |
| D-03 | ¿La vinculación requiere aceptación mutua? ¿Cómo se revoca? ¿Se comparte también la lista de deseos o solo las preferencias? | RF-06, RF-08 a RF-10, SEG-02 |
| D-04 | ¿Para qué cuentas será obligatorio u opcional el doble factor? ¿Qué método y mecanismo de recuperación se usarán? | RF-03, SEG-03 |

## Cómo desarrollar un cambio con SDD

1. **Especificar.** Describir la necesidad, asignar un ID estable y escribir un escenario de aceptación. Añadir un caso de error o acceso denegado cuando corresponda.
2. **Aclarar.** Resolver las decisiones que afecten al cambio y trasladar las respuestas a los requisitos. Conservar los ID para mantener el historial.
3. **Planificar.** Identificar las pantallas, operaciones del backend y datos afectados. Dividir el trabajo en tareas vinculadas al ID.
4. **Implementar y verificar.** Preparar las pruebas a partir de los escenarios, implementar el cambio y ejecutar las pruebas relacionadas.
5. **Revisar.** Incluir en la solicitud de cambios los ID cubiertos, los resultados de las pruebas y cualquier decisión pendiente que limite el alcance.

Por ejemplo, para incorporar contactos por QR, primero se define en D-03 cuándo queda autorizado un contacto. Después se actualizan RF-09 y RF-10 y se comprueba tanto la vinculación correcta como el rechazo de una consulta sin permiso (SEG-02).

Un requisito se considera completado cuando su comportamiento coincide con la especificación, se han resuelto las decisiones que lo condicionan y existen resultados de prueba que demuestran el cumplimiento de sus criterios.
