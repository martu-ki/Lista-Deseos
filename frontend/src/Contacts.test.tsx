import { afterEach, expect, it, vi } from "vitest";
import {
  cleanup,
  render,
  screen,
  fireEvent,
  waitFor,
} from "@testing-library/react";
import { Contacts } from "./Contacts";
import { MyCode, Scan } from "./ContactQR";
const user = { id: "me", username: "ana", display_name: "Ana" };
const peer = { id: "other", username: "luis", display_name: "Luis" };
afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
  vi.unstubAllGlobals();
});
function mount(received = false) {
  let state = received ? "PENDING" : "";
  const request = vi.fn(async (path: string, options: RequestInit) => {
    if (path.endsWith("/csrf")) return Response.json({ csrfToken: "token" });
    if (path.endsWith("/resolve")) return Response.json(peer);
    if (options.method === "POST") state = "PENDING";
    if (options.method === "PATCH") {
      const { action } = JSON.parse(String(options.body));
      state =
        action === "ACCEPT" ? "ACCEPTED" : action === "BLOCK" ? "BLOCKED" : "";
    }
    const relation = {
      id: "pair",
      sender_id: received ? peer.id : user.id,
      state,
      peer,
    };
    return Response.json(
      options.method === "GET" ? { items: state ? [relation] : [] } : relation,
    );
  });
  vi.stubGlobal("fetch", request);
  render(<Contacts user={user} onExpired={vi.fn()} />);
  return request;
}
it("busca por usuario sin enviar la solicitud hasta la confirmación", async () => {
  const requests = mount();
  await screen.findByText(/Aún no tienes contactos/);
  fireEvent.change(screen.getByLabelText("Nombre de usuario"), {
    target: { value: "@luis" },
  });
  fireEvent.click(screen.getByText("Buscar usuario"));
  await screen.findByText("Luis");
  expect(
    requests.mock.calls.filter(
      ([path, options]) =>
        path.endsWith("/contacts") && options.method === "POST",
    ),
  ).toHaveLength(0);
  fireEvent.click(screen.getByText("Enviar solicitud"));
  await screen.findByText("Solicitud enviada.");
  expect(screen.queryByText("Aceptar")).toBeNull();
  fireEvent.click(screen.getByText("Retirar solicitud"));
  await screen.findByText("Solicitud retirada.");
});
it("acepta, bloquea y desbloquea sin restituir el vínculo", async () => {
  vi.spyOn(window, "confirm").mockReturnValue(true);
  mount(true);
  await screen.findByText(/Aún no tienes contactos/);
  fireEvent.click(screen.getByText("Recibidas"));
  expect(screen.queryByText("Retirar solicitud")).toBeNull();
  fireEvent.click(screen.getByText("Aceptar"));
  await screen.findByText("Solicitud aceptada.");
  fireEvent.click(screen.getByText("Bloquear"));
  await screen.findByText("Usuario bloqueado.");
  fireEvent.click(screen.getByText("Bloqueados"));
  fireEvent.click(screen.getByText("Desbloquear"));
  await screen.findByText(/Usuario desbloqueado/);
  expect(screen.queryByText("Ver listas")).toBeNull();
});
it("cierra la cámara al salir del escáner", async () => {
  const stop = vi.fn();
  const getUserMedia = vi.fn(async () => ({ getTracks: () => [{ stop }] }));
  vi.stubGlobal("navigator", { mediaDevices: { getUserMedia } });
  vi.spyOn(HTMLMediaElement.prototype, "play").mockResolvedValue();
  const { unmount } = render(<Scan resolve={vi.fn()} />);
  fireEvent.click(screen.getByText("Abrir cámara"));
  await waitFor(() => expect(getUserMedia).toHaveBeenCalledOnce());
  unmount();
  expect(stop).toHaveBeenCalled();
});
it("ofrece una alternativa si la cámara no está disponible", async () => {
  vi.stubGlobal("navigator", {});
  render(<Scan resolve={vi.fn()} />);
  fireEvent.click(screen.getByText("Abrir cámara"));
  await screen.findByText(/No se pudo abrir/);
  expect(screen.getByText("Elegir imagen")).toBeTruthy();
});

it("lee el QR generado por Mi QR desde una imagen sin enviar sus píxeles", async () => {
  const token = "LD1:" + "a".repeat(32) + ":" + "b".repeat(43);
  const width = 224;
  const pixels = new Uint8ClampedArray(width * width * 4).fill(255);
  let scale = 1;
  const context = {
    scale: (n: number) => {
      scale = n;
    },
    fillRect: (x: number, y: number, w: number, h: number) => {
      if (w !== 1 || h !== 1) return;
      for (
        let row = Math.round(y * scale);
        row < Math.round((y + 1) * scale);
        row++
      ) {
        for (
          let col = Math.round(x * scale);
          col < Math.round((x + 1) * scale);
          col++
        ) {
          const offset = (row * width + col) * 4;
          pixels.fill(0, offset, offset + 3);
        }
      }
    },
    drawImage: vi.fn(),
    getImageData: () => ({ data: pixels, width, height: width }),
  };
  vi.spyOn(HTMLCanvasElement.prototype, "getContext").mockReturnValue(
    context as unknown as CanvasRenderingContext2D,
  );
  vi.stubGlobal("createImageBitmap", async () => ({
    width,
    height: width,
    close: vi.fn(),
  }));
  const resolve = vi.fn();
  render(
    <>
      <MyCode token={token} />
      <Scan resolve={resolve} />
    </>,
  );
  fireEvent.change(screen.getByLabelText("Elegir imagen"), {
    target: { files: [new File(["test"], "qr.png")] },
  });
  await waitFor(() => expect(resolve).toHaveBeenCalledWith(token));
});
