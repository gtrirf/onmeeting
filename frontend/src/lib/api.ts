export const API_URL = (import.meta.env.VITE_API_URL as string | undefined) ?? "http://localhost:8080";
const TOKEN_KEY = "onmeeting.token";

export class ApiError extends Error {
  constructor(public status: number, message: string) {
    super(message);
  }
}

export const tokenStore = {
  get: (): string | null => safe(() => localStorage.getItem(TOKEN_KEY)),
  set: (token: string) => safe(() => localStorage.setItem(TOKEN_KEY, token)),
  clear: () => safe(() => localStorage.removeItem(TOKEN_KEY)),
};

function safe<T>(fn: () => T): T | null {
  try {
    return fn();
  } catch {
    return null;
  }
}

let onUnauthorized: () => void = () => {};
export function setUnauthorizedHandler(handler: () => void) {
  onUnauthorized = handler;
}

async function request(path: string, init: RequestInit = {}): Promise<Response> {
  const headers = new Headers(init.headers);
  const token = tokenStore.get();
  if (token) headers.set("Authorization", `Bearer ${token}`);
  if (init.body && !(init.body instanceof FormData)) headers.set("Content-Type", "application/json");

  let response: Response;
  try {
    response = await fetch(`${API_URL}${path}`, { ...init, headers });
  } catch {
    throw new ApiError(0, "Server bilan aloqa yo'q");
  }
  if (response.status === 401 && token) onUnauthorized();
  if (!response.ok) {
    const body = await response.json().catch(() => null);
    const message =
      body?.error?.message ??
      (Array.isArray(body?.detail) ? body.detail.map((d: { msg: string }) => d.msg).join("; ") : null) ??
      `Xato: ${response.status}`;
    throw new ApiError(response.status, message);
  }
  return response;
}

export const api = {
  get: async <T>(path: string) => (await request(path)).json() as Promise<T>,
  post: async <T>(path: string, body?: unknown) =>
    (await request(path, {
      method: "POST",
      body: body instanceof FormData ? body : body === undefined ? undefined : JSON.stringify(body),
    })).json() as Promise<T>,
  patch: async <T>(path: string, body: unknown) =>
    (await request(path, { method: "PATCH", body: JSON.stringify(body) })).json() as Promise<T>,
  delete: async (path: string) => {
    await request(path, { method: "DELETE" });
  },
  /** Binary download as an object URL (audio, files): the API needs the token header. */
  blobUrl: async (path: string, method: "GET" | "POST" = "GET") =>
    URL.createObjectURL(await (await request(path, { method })).blob()),
};

export async function downloadFile(path: string, filename: string) {
  const url = await api.blobUrl(path);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  link.click();
  URL.revokeObjectURL(url);
}
