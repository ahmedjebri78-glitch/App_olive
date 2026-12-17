import { apiBase } from "./config";
import { tokenStore } from "./token";

export type ApiErrorKind = "config" | "network" | "http";

export class ApiError extends Error {
  constructor(
    public kind: ApiErrorKind,
    message: string,
    public status?: number,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

type Query = Record<string, string | number | boolean | null | undefined>;

interface RequestOptions {
  method?: "GET" | "POST" | "PATCH" | "PUT" | "DELETE";
  query?: Query;
  json?: unknown;
  form?: FormData;
  signal?: AbortSignal;
}

function buildUrl(path: string, query?: Query) {
  const url = new URL(`${apiBase()}/api${path}`);
  Object.entries(query ?? {}).forEach(([k, v]) => {
    if (v !== undefined && v !== null && v !== "") url.searchParams.set(k, String(v));
  });
  return url.toString();
}

/** FastAPI returns `detail` as a string or as a list of validation errors. */
function extractDetail(body: unknown): string | undefined {
  if (!body || typeof body !== "object" || !("detail" in body)) return undefined;
  const detail = (body as { detail: unknown }).detail;
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) {
    return detail
      .map((d) => (d && typeof d === "object" && "msg" in d ? String((d as { msg: unknown }).msg) : ""))
      .filter(Boolean)
      .join(" · ");
  }
  return undefined;
}

export async function api<T>(path: string, opts: RequestOptions = {}): Promise<T> {

  const headers: Record<string, string> = { Accept: "application/json" };
  const token = tokenStore.get();
  if (token) headers.Authorization = `Bearer ${token}`;

  let body: BodyInit | undefined;
  if (opts.form) {
    body = opts.form;
  } else if (opts.json !== undefined) {
    headers["Content-Type"] = "application/json";
    body = JSON.stringify(opts.json);
  }

  let res: Response;
  try {
    res = await fetch(buildUrl(path, opts.query), {
      method: opts.method ?? "GET",
      headers,
      body,
      signal: opts.signal,
    });
  } catch (err) {
    if ((err as Error)?.name === "AbortError") throw err;
    throw new ApiError("network", `Unable to reach the API at ${apiBase()}.`);
  }

  const text = await res.text();
  let data: unknown = undefined;
  if (text) {
    try {
      data = JSON.parse(text);
    } catch {
      data = text;
    }
  }

  if (!res.ok) {
    throw new ApiError("http", extractDetail(data) ?? `HTTP ${res.status}`, res.status);
  }
  return data as T;
}

/** POST JSON and return the binary body (e.g. MP3 audio). Same errors as `api`. */
export async function apiBlob(path: string, json: unknown): Promise<Blob> {
  const headers: Record<string, string> = { "Content-Type": "application/json" };
  const token = tokenStore.get();
  if (token) headers.Authorization = `Bearer ${token}`;
  let res: Response;
  try {
    res = await fetch(buildUrl(path), { method: "POST", headers, body: JSON.stringify(json) });
  } catch {
    throw new ApiError("network", `Unable to reach the API at ${apiBase()}.`);
  }
  if (!res.ok) {
    let detail: string | undefined;
    try {
      detail = extractDetail(await res.json());
    } catch {
      /* not JSON */
    }
    throw new ApiError("http", detail ?? `HTTP ${res.status}`, res.status);
  }
  return res.blob();
}
