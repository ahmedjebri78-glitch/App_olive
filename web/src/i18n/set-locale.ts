"use client";

import { directionOf, LOCALE_COOKIE, type Locale } from "./config";

/** Persists the UI language in a cookie read by the server on the next render. */
export function persistLocale(locale: Locale) {
  document.cookie = `${LOCALE_COOKIE}=${locale}; path=/; max-age=31536000; samesite=lax`;
  document.documentElement.lang = locale;
  document.documentElement.dir = directionOf(locale);
}
