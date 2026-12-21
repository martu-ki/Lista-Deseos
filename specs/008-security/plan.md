# 008 · Seguridad y recuperación · Plan técnico propuesto

[Índice](../../README.md) · [Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

1. **MySQL** — Definir el modelo y las restricciones para estos datos: secretos, hashes, intentos y eventos.
2. **Python** — Integrar con 001 y precisar umbrales y verificación reforzada antes de implementar. Especificar entradas, permisos y respuestas de error antes de exponer las operaciones.
3. **React** — Activación TOTP, recuperación y alertas. Mostrar estados de carga, confirmación y error.
4. **Verificación** — Ejecutar los casos 008-1 a 008-5 en integración y comprobar que la interfaz refleja la respuesta del servidor.
