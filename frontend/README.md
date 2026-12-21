# React · Fase 2

[Arranque con Compose](../README.md) · [Arquitectura](../docs/architecture/README.md)

React Router monta la portada y los formularios. La ruta #diagnostico conserva la comprobación de disponibilidad. Vite sirve TypeScript y Tailwind CSS. Nginx enruta las consultas de salud al backend en el mismo origen. Mantener las credenciales fuera del navegador.

```sh
docker compose exec frontend npm run lint
docker compose exec frontend npm test
docker compose exec frontend npm run build
```

Para actualizar dependencias, usar Node 24 y npm desde frontend y versionar package-lock.json. La imagen ejecuta npm ci.


La [Fase 2](../specs/002-user-profile/plan.md) añade perfil, fotografía, privacidad y cambio de contraseña.
