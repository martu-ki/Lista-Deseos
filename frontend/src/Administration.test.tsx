import { afterEach, it, expect, vi } from "vitest";
import {
  cleanup,
  render,
  screen,
  fireEvent,
  waitFor,
} from "@testing-library/react";
import { Administration } from "./Administration";
import { Contacts } from "./Contacts";
import { App } from "./App";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
  history.replaceState(null, "", "/");
});
const peer = { id: "client", username: "luisa", display_name: "Luisa" };
function setup() {
  let state = "ACTIVE";
  let report = "OPEN";
  const request = vi.fn(async (path: string, options: RequestInit) => {
    if (path.endsWith("/csrf")) return Response.json({ csrfToken: "token" });
    if (path.endsWith("admin/session")) return Response.json({ role: "ADMIN" });
    if (path.endsWith("admin/stats"))
      return Response.json({
        users: 3,
        active_subscriptions: 1,
        open_reports: 1,
      });
    if (path.endsWith("subscription"))
      return Response.json({ state: "ACTIVE", plan: "PREMIUM" });
    if (path.endsWith("suspend") || path.endsWith("reactivate")) {
      state = path.endsWith("suspend") ? "SUSPENDED" : "ACTIVE";
      return new Response(null, { status: 204 });
    }
    if (path.endsWith("reports/one")) {
      report = JSON.parse(String(options.body)).status;
      return Response.json({});
    }
    if (path.endsWith("/reports"))
      return Response.json({
        items: [
          { id: "one", user_id: "client", status: report, reason: "Spam" },
        ],
      });
    if (path.endsWith("/audit"))
      return Response.json({
        items: [
          {
            id: "event",
            actor_id: "a",
            action: "SUSPEND",
            target: "client",
            created_at: "2026-01-01T00:00:00Z",
          },
        ],
      });
    return Response.json({ items: [{ ...peer, state }] });
  });
  vi.stubGlobal("fetch", request);
  render(<Administration onExit={vi.fn()} />);
  return request;
}
it("exige motivo y confirma la suspensión y la reactivación", async () => {
  const request = setup();
  await screen.findByText("Cuentas de cliente");
  fireEvent.click(screen.getByText("Usuarios"));
  fireEvent.click(await screen.findByText("Suspender"));
  const submit = screen.getByText("Confirmar suspensión") as HTMLButtonElement;
  expect(submit.disabled).toBe(true);
  fireEvent.change(screen.getByLabelText("Motivo de suspensión"), {
    target: { value: "Spam" },
  });
  fireEvent.click(submit);
  await screen.findByText("Suspendida");
  expect(
    request.mock.calls.find(([p]) => p.endsWith("/suspend"))?.[1].body,
  ).toBe('{"reason":"Spam"}');
  fireEvent.click(screen.getByText("Reactivar"));
  fireEvent.click(screen.getByText("Confirmar reactivación"));
  await screen.findByText("Activa");
});
it("consulta el plan, revisa un reporte y muestra auditoría sin acciones de borrado", async () => {
  setup();
  await screen.findByText("Cuentas de cliente");
  fireEvent.click(screen.getByText("Suscripciones"));
  fireEvent.click(await screen.findByText("Ver suscripción"));
  await screen.findByText(/Premium · Activa/);
  fireEvent.click(screen.getByText("Reportes"));
  fireEvent.click(await screen.findByText("Revisar"));
  await screen.findByText("En revisión");
  vi.spyOn(window, "confirm").mockReturnValue(true);
  fireEvent.click(screen.getByText("Cerrar reporte"));
  await screen.findByText("Cerrado");
  fireEvent.click(screen.getByText("Auditoría"));
  await screen.findByText("Suspensión");
  expect(screen.queryByText("Eliminar")).toBeNull();
});
it("impide a un cliente acceder al panel incluso por URL", async () => {
  history.replaceState(null, "", "/#admin");
  const request = vi.fn(async () => Response.json({ ...peer, role: "CLIENT" }));
  vi.stubGlobal("fetch", request);
  render(<App />);
  await screen.findByText(/Acceso reservado/);
  expect(request).toHaveBeenCalledTimes(1);
  expect(screen.queryByText("Usuarios")).toBeNull();
});
it("no solicita datos si falla la comprobación de sesión", async () => {
  const exit = vi.fn();
  const request = vi.fn(async () =>
    Response.json(
      { code: "FORBIDDEN", message: "Sin acceso" },
      { status: 403 },
    ),
  );
  vi.stubGlobal("fetch", request);
  render(<Administration onExit={exit} />);
  await waitFor(() => expect(exit).toHaveBeenCalledWith("Sin acceso"));
  expect(request).toHaveBeenCalledTimes(1);
});
it("permite reportar un contacto sin bloquearlo", async () => {
  const request = vi.fn(async (path: string) =>
    path.endsWith("/csrf")
      ? Response.json({ csrfToken: "token" })
      : Response.json({ items: [{ id: "r", state: "ACCEPTED", peer }] }),
  );
  vi.stubGlobal("fetch", request);
  render(
    <Contacts
      user={{ id: "u", username: "ana", display_name: "Ana" }}
      onExpired={vi.fn()}
    />,
  );
  fireEvent.click(await screen.findByText("Reportar"));
  fireEvent.change(screen.getByLabelText(/Motivo del reporte/), {
    target: { value: "Spam" },
  });
  fireEvent.click(screen.getByText("Enviar reporte"));
  await screen.findByText("Reporte enviado.");
  expect(request.mock.calls.map(([path]) => path)).toEqual([
    "/api/v1/contacts",
    "/api/v1/auth/csrf",
    "/api/v1/reports",
  ]);
});
