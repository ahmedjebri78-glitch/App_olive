import createNextIntlPlugin from "next-intl/plugin";

const withNextIntl = createNextIntlPlugin("./src/i18n/request.ts");

/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  // AI answers (Gemini, scan explanations, harvest analysis) can take over 30 s: let the /api proxy wait.
  experimental: { proxyTimeout: 180_000 },
  // The browser talks only to this website; /api and /health are forwarded to the FastAPI backend.
  // BACKEND_URL is server-side (not shipped to the browser): http://127.0.0.1:8000 locally, the online API in production.
  async rewrites() {
    const backend = (process.env.BACKEND_URL ?? "http://127.0.0.1:8000").replace(/\/+$/, "");
    return [
      { source: "/api/:path*", destination: `${backend}/api/:path*` },
      { source: "/health", destination: `${backend}/health` },
    ];
  },
  // The drone and the old weather-station pages were replaced by the soil PCB nodes page.
  async redirects() {
    return [
      { source: "/drone", destination: "/nodes", permanent: false },
      { source: "/monitoring", destination: "/nodes", permanent: false },
      { source: "/map", destination: "/nodes", permanent: false },
    ];
  },
};

export default withNextIntl(nextConfig);
