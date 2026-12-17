/** Public base URL of the FastAPI backend. Only public, non-secret config lives here.
 *  Empty (recommended): the browser calls the website itself (/api/...), and Next.js forwards to the backend
 *  (see next.config.mjs). That way a phone on the same Wi-Fi, or an online deployment, works with one address. */
export const API_URL = (process.env.NEXT_PUBLIC_API_URL ?? "").replace(/\/+$/, "");

export function apiBase(): string {
  if (API_URL) return API_URL;
  return typeof window !== "undefined" ? window.location.origin : "";
}

export const DEFAULT_FARM_ID = "farm-sfax-01";
