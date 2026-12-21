import { afterEach, expect, it, vi } from "vitest";
import {
  cleanup,
  render,
  screen,
  fireEvent,
  waitFor,
} from "@testing-library/react";
import { Profile } from "./Profile";
import type { User } from "./api";

const user: User = {
  id: "a",
  username: "ana",
  display_name: "Ana",
  email: "ana@example.org",
  role: "CLIENT",
  totp_enabled: false,
  photo_access: { visibility: "CONTACTS", recipients: [] },
  birthday_access: { visibility: "PRIVATE", recipients: [] },
};
function open(page: string) {
  const fetcher = vi.fn();
  vi.stubGlobal("fetch", fetcher);
  if (page === "privacidad")
    fetcher.mockResolvedValueOnce(Response.json({ items: [] }));
  fetcher.mockResolvedValueOnce(Response.json({ csrfToken: "token" }));
  const props = {
    user,
    screen: page,
    setUser: vi.fn(),
    onExpired: vi.fn(),
    onSessions: vi.fn(),
    onAdmin: vi.fn(),
  };
  render(<Profile {...props} />);
  return { ...props, fetcher };
}
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});
it("envía solo campos editables y conserva el correo verificado", async () => {
  const { fetcher, setUser } = open("cuenta");
  fetcher.mockResolvedValueOnce(
    Response.json({ ...user, display_name: "Ana Vega" }),
  );
  expect(screen.getByDisplayValue(user.email).hasAttribute("readonly")).toBe(
    true,
  );
  fireEvent.change(screen.getByLabelText("Nombre público"), {
    target: { value: "Ana Vega" },
  });
  fireEvent.click(screen.getByText("Guardar cambios"));
  await screen.findByText("Datos personales guardados.");
  expect(JSON.parse(fetcher.mock.calls[1][1].body)).toEqual({
    display_name: "Ana Vega",
    username: "ana",
  });
  expect(setUser).toHaveBeenCalledOnce();
});
it("sube la fotografía sin sustituir el tipo multipart", async () => {
  const { fetcher } = open("cuenta");
  fetcher.mockResolvedValueOnce(Response.json({ ...user, photo: "/photo" }));
  vi.stubGlobal("URL", {
    createObjectURL: () => "blob:test",
    revokeObjectURL: vi.fn(),
  });
  const file = new File(["photo"], "a.png", { type: "image/png" });
  fireEvent.change(screen.getByLabelText("Seleccionar fotografía"), {
    target: { files: [file] },
  });
  fireEvent.click(screen.getByText("Guardar foto"));
  await screen.findByText("Foto guardada.");
  expect(fetcher.mock.calls[1][1].body.get("file").name).toBe("a.png");
  expect(fetcher.mock.calls[1][1].headers).toEqual({ "X-CSRFToken": "token" });
});
it("cambia solo la política de foto y explica la ausencia de contactos", async () => {
  const { fetcher } = open("privacidad");
  fetcher.mockResolvedValueOnce(new Response(null, { status: 204 }));
  fireEvent.click(screen.getAllByText("Elegir contactos")[0]);
  await screen.findByText(/Aún no tienes contactos/);
  fireEvent.click(screen.getAllByText("Solo yo")[0]);
  fireEvent.click(screen.getByText("Guardar visibilidad de foto"));
  await screen.findByText("Privacidad guardada.");
  expect(fetcher.mock.calls[2][0]).toBe("/api/v1/me/photo-access");
});
it("confirma la contraseña y pide iniciar sesión tras el cambio", async () => {
  const { fetcher, onExpired } = open("seguridad");
  fetcher.mockResolvedValueOnce(new Response(null, { status: 204 }));
  const inputs = [
    "Contraseña actual",
    "Nueva contraseña",
    "Repetir contraseña nueva",
  ];
  inputs.forEach((name, i) =>
    fireEvent.change(screen.getByLabelText(name), {
      target: { value: "ClaveTemporal-" + i },
    }),
  );
  const button = screen.getByRole("button", { name: "Cambiar contraseña" });
  fireEvent.click(button);
  expect(screen.getByRole("alert").textContent).toContain("no coinciden");
  expect(fetcher).not.toHaveBeenCalled();
  fireEvent.change(screen.getByLabelText(inputs[2]), {
    target: { value: "ClaveTemporal-1" },
  });
  fireEvent.click(button);
  await waitFor(() => expect(onExpired).toHaveBeenCalledOnce());
});
