"use client";

import { Toaster } from "sonner";
import { AuthProvider } from "./auth-provider";
import { QueryProvider } from "./query-provider";

export function AppProviders({ children, dir }: { children: React.ReactNode; dir: "ltr" | "rtl" }) {
  return (
    <QueryProvider>
      <AuthProvider>{children}</AuthProvider>
      <Toaster position={dir === "rtl" ? "top-left" : "top-right"} richColors dir={dir} />
    </QueryProvider>
  );
}
