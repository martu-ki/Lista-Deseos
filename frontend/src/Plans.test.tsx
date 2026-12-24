import { afterEach, expect, it, vi } from "vitest";
import { cleanup, render, screen, fireEvent } from "@testing-library/react";
import { MyPlan } from "./Plans";
const premium = {
  name: "PREMIUM",
  monthly_clp: 1990,
  annual_clp: 19900,
  lists: null,
  contacts: null,
  wishes_per_list: null,
  images_per_wish: 5,
  features: ["EVENTS", "HISTORY"],
};
const free = {
  ...premium,
  name: "FREE",
  lists: 1,
  contacts: 15,
  wishes_per_list: 20,
  images_per_wish: 1,
  features: [],
  monthly_clp: 0,
  annual_clp: 0,
};
const initial = {
  plan: "FREE",
  state: "FREE",
  limits: free,
  usage: { lists: 1, contacts: 2, wishes_per_list: 20, images_per_wish: 1 },
};
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});
function open(active = false) {
  let sub: object = active
    ? {
        ...initial,
        plan: "PREMIUM",
        limits: premium,
        state: "ACTIVE",
        interval: "MONTH",
        covered_until: "2030-11-20T00:00:00Z",
      }
    : initial;
  const request = vi.fn(async (path: string, opts: RequestInit) => {
    if (path.endsWith("/plans"))
      return Response.json({ items: [free, premium] });
    if (path.endsWith("/csrf")) return Response.json({ csrfToken: "token" });
    if (path.endsWith("/checkouts")) {
      const pending = {
        id: "test",
        amount_clp: 19900,
        interval: JSON.parse(String(opts.body)).interval,
      };
      sub = { ...initial, pending, state: "PENDING_PAYMENT" };
      return Response.json(pending, { status: 201 });
    }
    if (path.endsWith("/cancel"))
      sub = active ? { ...sub, state: "CANCELLED" } : initial;
    return Response.json(sub);
  });
  vi.stubGlobal("fetch", request);
  render(<MyPlan onExpired={vi.fn()} />);
  return request;
}
it("muestra el consumo, solicita un año sin activar y permite anular", async () => {
  const request = open();
  await screen.findByText("20 / 20");
  fireEvent.click(screen.getByText("Anual"));
  fireEvent.click(screen.getByText("Solicitar Premium anual"));
  await screen.findByText("Pago pendiente");
  expect(screen.getByText("Gratis")).toBeTruthy();
  expect(request).toHaveBeenCalledWith(
    "/api/v1/checkouts",
    expect.objectContaining({
      headers: expect.objectContaining({
        "Idempotency-Key": expect.any(String),
      }),
      body: JSON.stringify({ interval: "YEAR" }),
    }),
  );
  fireEvent.click(screen.getByText("Anular solicitud"));
  fireEvent.click(screen.getByText("Confirmar cancelación"));
  await screen.findByText("Sin costo");
});
it("mantiene los beneficios hasta el final de la cobertura", async () => {
  open(true);
  fireEvent.click(await screen.findByText("Cancelar renovación"));
  fireEvent.click(screen.getByText("Confirmar cancelación"));
  await screen.findByText("Renovación cancelada");
  expect(screen.getByText("Premium")).toBeTruthy();
  expect(screen.getByText(/2030/)).toBeTruthy();
  expect(screen.getByText("1 / 5")).toBeTruthy();
});
