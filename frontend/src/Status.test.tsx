import { fireEvent, render, screen } from "@testing-library/react";
import { expect, it, vi } from "vitest";
import { Status } from "./Status";

it("permite reintentar tras un fallo y muestra la recuperación", async () => {
  const request = vi
    .fn()
    .mockResolvedValueOnce(new Response(null, { status: 503 }))
    .mockResolvedValueOnce(Response.json({ status: "ready" }));
  vi.stubGlobal("fetch", request);
  render(<Status />);
  fireEvent.click(await screen.findByText("Reintentar"));
  expect(await screen.findByText("Django y MySQL disponibles")).toBeTruthy();
  expect(request).toHaveBeenCalledWith("/health/ready", expect.anything());
  vi.unstubAllGlobals();
});
