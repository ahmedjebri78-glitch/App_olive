"use client";

import { useEffect } from "react";
import { usePathname, useRouter } from "next/navigation";
import { Loader2 } from "lucide-react";
import { useAuth } from "@/providers/auth-provider";
import { FarmProvider } from "@/providers/farm-provider";
import { BottomNav } from "./bottom-nav";
import { MobileTopbar } from "./mobile-topbar";
import { Sidebar } from "./sidebar";

/** Authenticated application chrome: sidebar on desktop, top bar + bottom nav on mobile. */
export function AppShell({ children }: { children: React.ReactNode }) {
  const { token, hydrated } = useAuth();
  const router = useRouter();
  const pathname = usePathname();

  useEffect(() => {
    if (hydrated && !token) router.replace(`/login?next=${encodeURIComponent(pathname)}`);
  }, [hydrated, token, router, pathname]);

  if (!hydrated || !token) {
    return (
      <div className="grid min-h-dvh place-items-center">
        <Loader2 className="size-8 animate-spin text-primary" aria-hidden />
      </div>
    );
  }

  return (
    <FarmProvider>
      <Sidebar />
      <div className="lg:ps-[17rem]">
        <MobileTopbar />
        <main className="mx-auto w-full max-w-6xl px-4 pb-28 pt-6 sm:px-6 lg:pb-10 lg:pt-8">{children}</main>
      </div>
      <BottomNav />
    </FarmProvider>
  );
}
