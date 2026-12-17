# OliveShield AI — Web frontend

Next.js (App Router) + TypeScript + Tailwind + shadcn/ui, TanStack Query, react-leaflet (OpenStreetMap), Recharts and next-intl (French default, Arabic RTL, English).
It talks to the existing FastAPI backend over REST — there is no backend code here.

## Run

```powershell
cd web
copy .env.example .env.local   # set NEXT_PUBLIC_API_URL (default http://127.0.0.1:8000)
npm install
npm run dev                     # http://localhost:3000
```

Start the backend first (see the root README). Use **"Essayer le compte démo"** on the login page for an instant session.

Scripts: `npm run dev`, `npm run build`, `npm start`, `npm run typecheck`.

## Structure

```
messages/            fr.json, ar.json, en.json (same keys)
src/app/             routes only — (auth)/login|register, (app)/dashboard|scan|assistant|monitoring|risk|drone|map|trees/[id]|history|notifications|profile|settings|more
src/features/<x>/    page-level UI per feature (dashboard, scan, assistant, …)
src/components/ui/   shadcn/ui primitives
src/components/common/  shared: error/empty states, DemoBadge, status badges, skeletons, QueryView
src/components/layout/  AppShell (auth guard), Sidebar (desktop), BottomNav + top bar (mobile)
src/lib/api/         client.ts (fetch + ApiError), endpoints.ts, types.ts (mirror of backend schemas), query-keys.ts
src/providers/       TanStack Query, auth (token in localStorage), active farm
src/i18n/            locale cookie (NEXT_LOCALE) → messages + dir="rtl" for Arabic
```

## Behaviour notes

- **API errors**: unreachable server, missing `NEXT_PUBLIC_API_URL`, and HTTP errors (with FastAPI `detail`) each show an explicit message with a retry button.
- **Demo data**: a "Données de démo" badge appears wherever the backend returns `is_simulated` / `is_demo_mode`.
- **Confidence ≠ severity**: severity is displayed only from `estimated_severity`; empty or "Not estimated" → "Non estimée".
- **Scan result**: the backend has no GET-by-id for analyses, so the result is kept in `sessionStorage` (the image preview only for the current visit). Analyses remain available in History and on the tree page.
- **Language**: Settings → Langue (also on the login page). Stored in a cookie and synced to the profile's `preferred_language`.
- **Weather** (`/weather` + dashboard card): live OpenWeatherMap data at the farm GPS, 48 h charts, 5-day table and a disease-risk prediction computed from the weather. The OpenWeatherMap key lives only in `backend/.env`.
- **Chat**: messages are sent with `preferred_language: "auto"`; the backend detects French, Arabic, English or Tunisian Darija (Arabic script or Arabizi) and the LLM answers in the same language.
- Only `NEXT_PUBLIC_API_URL` is read from the environment; no secrets live in the frontend.
