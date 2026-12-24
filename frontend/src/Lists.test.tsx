import { afterEach, expect, it, vi } from "vitest";
import { cleanup, render, screen, fireEvent } from "@testing-library/react";
import { Lists } from "./Lists";
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});
function mount(count: number) {
  const items = Array.from({ length: count }, (_, id) => ({
    id: String(id),
    title: "Libro " + id,
    images: [],
  }));
  vi.stubGlobal(
    "fetch",
    vi.fn(async (path: string, options: RequestInit) => {
      if (path.endsWith("/csrf")) return Response.json({ csrfToken: "test" });
      if (path.endsWith("/lists"))
        return Response.json({
          items: [
            {
              id: "a",
              title: "Navidad",
              access: { visibility: "PRIVATE", recipients: [] },
            },
          ],
        });
      if (path.endsWith("/me/subscription"))
        return Response.json({
          limits: {
            lists: 1,
            images_per_wish: 1,
            wishes_per_list: 20,
            features: [],
          },
        });
      if (options.method === "POST") {
        const input = JSON.parse(String(options.body));
        items.push({ ...input, id: "new", images: [] });
        return Response.json(input);
      }
      return Response.json({ items });
    }),
  );
  render(<Lists contacts={[]} onExpired={vi.fn()} />);
}
it("ofrece Premium al llegar al límite sin ocultar deseos", async () => {
  mount(20);
  expect(
    (await screen.findByText("Ver plan Premium")).getAttribute("href"),
  ).toBe("#suscripcion");
  expect(screen.queryByText("Añadir deseo")).toBeNull();
  expect(screen.getByText("Libro 19")).toBeTruthy();
});
it("guarda un deseo con enlace y vuelve a consultar la lista", async () => {
  mount(0);
  fireEvent.click(await screen.findByText("Añadir deseo"));
  fireEvent.change(screen.getByLabelText("Nombre del deseo"), {
    target: { value: "Auriculares" },
  });
  fireEvent.change(screen.getByLabelText(/Enlace HTTPS/), {
    target: { value: "https://example.org/audio" },
  });
  fireEvent.click(screen.getByText("Guardar deseo"));
  expect(await screen.findByText("Auriculares")).toBeTruthy();
  expect(screen.getByText("Ver enlace").getAttribute("href")).toBe(
    "https://example.org/audio",
  );
});
