import { afterEach, expect, it, vi } from "vitest";
import { cleanup, render, screen, fireEvent } from "@testing-library/react";
import { Preferences, SharedPreferences } from "./Preferences";
import { Contacts } from "./Contacts";

afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
  vi.unstubAllGlobals();
});
function editor(initial: unknown[] = []) {
  let saved = initial;
  const request = vi.fn(async (path: string, opts: RequestInit) => {
    if (path.endsWith("/csrf")) return Response.json({ csrfToken: "token" });
    if (path.endsWith("/audience"))
      return Response.json({ items: [{ id: "ana", username: "ana" }] });
    if (opts.method === "PUT") {
      saved = JSON.parse(String(opts.body));
      return new Response(null, { status: 204 });
    }
    return Response.json({ items: saved });
  });
  vi.stubGlobal("fetch", request);
  render(<Preferences onExpired={vi.fn()} />);
  return () => saved;
}
function change(label: string, value: string) {
  fireEvent.change(screen.getByLabelText(label), { target: { value } });
}
it("guarda los cuatro tipos con las tallas privadas por defecto", async () => {
  const saved = editor();
  await screen.findByLabelText("Color 1");
  change("Color 1", "Azul");
  change("Talla 1", "M");
  change("Tipo de regalo 1", "Camiseta");
  change("Estilo 1", "Casual");
  fireEvent.click(screen.getByText("Guardar preferencias"));
  await screen.findByText("Preferencias guardadas.");
  const access = { visibility: "CONTACTS", recipients: [] };
  expect(saved()).toEqual([
    { key: "COLOR", value: "Azul", access },
    {
      key: "SIZE",
      value: "M",
      access: { visibility: "PRIVATE", recipients: [] },
    },
    { key: "TYPE", value: "Camiseta", access },
    { key: "STYLE", value: "Casual", access },
  ]);
});
it("comparte solo una talla con Ana y exige selección", async () => {
  const saved = editor();
  await screen.findByLabelText("Talla 1");
  change("Talla 1", "M");
  fireEvent.click(screen.getByText("Añadir talla"));
  change("Talla 2", "Calzado 40");
  change("Visibilidad de talla 1", "SELECTED_CONTACTS");
  expect(
    screen.getByText("Guardar preferencias").closest("button")?.disabled,
  ).toBe(true);
  fireEvent.click(screen.getByLabelText("@ana"));
  fireEvent.click(screen.getByText("Guardar preferencias"));
  await screen.findByText("Preferencias guardadas.");
  expect(saved()).toEqual([
    {
      key: "SIZE",
      value: "M",
      access: { visibility: "SELECTED_CONTACTS", recipients: ["ana"] },
    },
    {
      key: "SIZE",
      value: "Calzado 40",
      access: { visibility: "PRIVATE", recipients: [] },
    },
  ]);
});
it("puede cancelar el borrado y quitar el último valor", async () => {
  const saved = editor([
    {
      key: "COLOR",
      value: "Azul",
      access: { visibility: "CONTACTS", recipients: [] },
    },
  ]);
  const confirm = vi
    .spyOn(window, "confirm")
    .mockReturnValueOnce(false)
    .mockReturnValueOnce(true);
  fireEvent.click(await screen.findByLabelText("Quitar color 1"));
  fireEvent.click(screen.getByText("Guardar preferencias"));
  expect(saved()).toHaveLength(1);
  fireEvent.click(screen.getByText("Guardar preferencias"));
  await screen.findByText("Preferencias guardadas.");
  expect(confirm).toHaveBeenCalledTimes(2);
  expect(saved()).toEqual([]);
});
it("consulta los gustos autorizados desde un contacto aceptado", async () => {
  const user = { id: "me", username: "ana", display_name: "Ana" };
  const peer = { id: "friend", username: "luis", display_name: "Luis" };
  vi.stubGlobal(
    "fetch",
    vi.fn(async (path: string) =>
      Response.json({
        items: path.endsWith("/users/friend/preferences")
          ? [{ key: "COLOR", value: "Verde" }]
          : [{ id: "p", state: "ACCEPTED", peer }],
      }),
    ),
  );
  render(<Contacts user={user} onExpired={vi.fn()} />);
  fireEvent.click(await screen.findByText("Ver preferencias"));
  expect(await screen.findByText("Verde")).toBeTruthy();
  expect(screen.queryByText("Tallas")).toBeNull();
  fireEvent.click(screen.getByText("Cerrar preferencias"));
  expect(screen.queryByText("Verde")).toBeNull();
});
it("no muestra campos vacíos ni privados", async () => {
  vi.stubGlobal(
    "fetch",
    vi.fn(async () => Response.json({ items: [] })),
  );
  render(<SharedPreferences id="friend" onExpired={vi.fn()} />);
  expect(
    await screen.findByText("No hay preferencias compartidas contigo."),
  ).toBeTruthy();
  expect(screen.queryByText("Tallas")).toBeNull();
});
