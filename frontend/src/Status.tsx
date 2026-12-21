import { useEffect, useState } from "react";

export function Status() {
  const [attempt, retry] = useState(0);
  const [state, setState] = useState("checking");
  useEffect(() => {
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 8000);
    let active = true;
    async function check() {
      try {
        const response = await fetch("/health/ready", {
          signal: controller.signal,
          cache: "no-store",
        });
        if (!response.ok || (await response.json()).status !== "ready")
          throw new Error();
        if (active) setState("ok");
      } catch {
        if (active) setState("error");
      } finally {
        clearTimeout(timeout);
      }
    }
    void check();
    return () => {
      active = false;
      clearTimeout(timeout);
      controller.abort();
    };
  }, [attempt]);

  return (
    <main className="grid min-h-screen place-items-center p-6">
      <article className="w-full max-w-lg rounded-3xl border border-emerald-950/10 bg-white p-9 shadow-sm">
        <p className="text-xs font-bold tracking-widest uppercase">
          Desarrollo · Fase 0
        </p>
        <h1 className="my-6 font-serif text-5xl">Lista de Deseos</h1>
        <p role="status" className="mb-7 flex items-center gap-3">
          <span
            className={`size-3 rounded-full ${state === "ok" ? "bg-emerald-600" : state === "error" ? "bg-red-600" : "bg-amber-500"}`}
          />
          {state === "checking"
            ? "Comprobando conexión…"
            : state === "ok"
              ? "Django y MySQL disponibles"
              : "No se pudo conectar con el servicio"}
        </p>
        <button
          disabled={state === "checking"}
          onClick={() => {
            setState("checking");
            retry(attempt + 1);
          }}
          className="rounded-full bg-emerald-900 px-5 py-3 text-sm font-medium text-white hover:bg-emerald-800 disabled:opacity-50"
        >
          {state === "error" ? "Reintentar" : "Volver a comprobar"}
        </button>
      </article>
    </main>
  );
}
