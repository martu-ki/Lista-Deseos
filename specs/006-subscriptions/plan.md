# 006 · Planes y suscripciones · Plan técnico propuesto

[Índice](../../README.md) · [Especificación](spec.md) · [Plan](plan.md) · [Tareas](tasks.md)

1. **MySQL** — Definir el modelo y las restricciones para estos datos: plan, estado, período cubierto y pagos.
2. **Python** — Centralizar cuotas y evaluar Mercado Pago mediante un adaptador que descarte confirmaciones duplicadas. Especificar entradas, permisos y respuestas de error antes de exponer las operaciones.
3. **React** — Portada, contratación, cancelación y beneficios. Mostrar estados de carga, confirmación y error.
4. **Verificación** — Ejecutar los casos 006-1 a 006-5 en integración y comprobar que la interfaz refleja la respuesta del servidor.
