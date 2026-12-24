export type Access = {
  visibility: "PRIVATE" | "CONTACTS" | "SELECTED_CONTACTS";
  recipients: string[];
};
export type User = {
  id: string;
  username: string;
  email: string;
  role: "ADMIN" | "CLIENT";
  totp_enabled: boolean;
  display_name: string;
  phone?: string;
  birthday?: string;
  photo?: string;
  photo_access: Access;
  birthday_access: Access;
};
export type Step = {
  state: "AUTHENTICATED" | "TOTP_REQUIRED" | "ENROLL_REQUIRED";
  challenge: string;
};
export class ApiError extends Error {
  constructor(
    message: string,
    public status: number,
    public code: string,
  ) {
    super(message);
  }
}
export async function api<T>(
  path: string,
  body?: object,
  method = body ? "POST" : "GET",
  idempotencyKey?: string,
): Promise<T> {
  const headers: Record<string, string> = {};
  if (idempotencyKey) headers["Idempotency-Key"] = idempotencyKey;
  if (!(body instanceof FormData)) headers["Content-Type"] = "application/json";
  if (method !== "GET")
    headers["X-CSRFToken"] = (
      await api<{ csrfToken: string }>("auth/csrf")
    ).csrfToken;
  const res = await fetch("/api/v1/" + path, {
    method,
    headers,
    body:
      body instanceof FormData ? body : body ? JSON.stringify(body) : undefined,
    cache: "no-store",
  });
  if (res.status === 204) return undefined as T;
  if (res.status === 413)
    throw new ApiError(
      "El archivo es demasiado grande. Elige una foto de hasta 5 MB.",
      413,
      "TOO_LARGE",
    );
  const data = await res.json();
  if (!res.ok)
    throw new ApiError(
      data.message || "No se pudo completar la solicitud.",
      res.status,
      data.code,
    );
  return data;
}
