import { afterEach, expect, it, vi } from "vitest";
import { cleanup, render, screen, fireEvent } from "@testing-library/react";
import { App } from "./App";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
  history.replaceState(null, "", "/");
});
function start(hash: string) {
  history.replaceState(null, "", "/#" + hash);
  vi.stubGlobal("scrollTo", vi.fn());
  const fetcher = vi
    .fn()
    .mockResolvedValueOnce(
      Response.json({ message: "Sin sesión" }, { status: 401 }),
    )
    .mockResolvedValueOnce(Response.json({ csrfToken: "csrf" }));
  vi.stubGlobal("fetch", fetcher);
  render(<App />);
  return fetcher;
}
it("muestra planes y accesos públicos", async () => {
  const fetcher = vi.fn().mockImplementation((path: string) =>
    Promise.resolve(
      path.endsWith("/plans")
        ? Response.json({
            items: [
              {
                name: "FREE",
                monthly_clp: 0,
                annual_clp: 0,
                lists: 1,
                contacts: 15,
                wishes_per_list: 20,
                images_per_wish: 1,
                features: [],
              },
              {
                name: "PREMIUM",
                monthly_clp: 1990,
                annual_clp: 19900,
                lists: null,
                contacts: null,
                wishes_per_list: null,
                images_per_wish: 5,
                features: [],
              },
            ],
          })
        : Response.json({ message: "Sin sesión" }, { status: 401 }),
    ),
  );
  vi.stubGlobal("fetch", fetcher);
  render(<App />);
  await screen.findByText("Premium");
  fireEvent.click(screen.getByText("Anual"));
  expect(screen.getByText(/Ahorras/).textContent).toContain("3.980");
  expect(screen.getByText("Premium")).toBeTruthy();
  expect(screen.getByText("Gratis")).toBeTruthy();
  expect(screen.getByText("Empezar gratis").getAttribute("href")).toBe(
    "#registro",
  );
  await screen.findByText("Iniciar sesión");
});
it("registra con CSRF y solicita verificar el correo", async () => {
  const fetcher = start("registro");
  fetcher.mockResolvedValueOnce(new Response(null, { status: 204 }));
  fireEvent.change(await screen.findByLabelText("Nombre de usuario"), {
    target: { value: "marti" },
  });
  fireEvent.change(screen.getByLabelText("Correo electrónico"), {
    target: { value: "test@example.org" },
  });
  fireEvent.change(screen.getByLabelText(/Contraseña/), {
    target: { value: "Ejemplo-test-445" },
  });
  fireEvent.click(screen.getByText("Crear cuenta gratis"));
  expect(await screen.findByText("Revisa tu correo")).toBeTruthy();
  expect(fetcher).toHaveBeenLastCalledWith(
    "/api/v1/auth/register",
    expect.objectContaining({
      headers: expect.objectContaining({ "X-CSRFToken": "csrf" }),
    }),
  );
});
it("exige un código antes de mostrar la cuenta", async () => {
  const fetcher = start("login");
  fetcher.mockResolvedValueOnce(
    Response.json({ state: "TOTP_REQUIRED", challenge: "demo" }),
  );
  fireEvent.change(await screen.findByLabelText("Correo electrónico"), {
    target: { value: "test@example.org" },
  });
  fireEvent.change(screen.getByLabelText("Contraseña"), {
    target: { value: "Ejemplo-test-445" },
  });
  fireEvent.click(screen.getByText("Entrar"));
  expect(await screen.findByLabelText("Código de 6 dígitos")).toBeTruthy();
  expect(screen.queryByText("Mi cuenta")).toBeNull();
});
