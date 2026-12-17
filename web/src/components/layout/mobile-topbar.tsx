"use client";

import Link from "next/link";
import { Bell, Settings } from "lucide-react";
import { useTranslations } from "next-intl";
import { Button } from "@/components/ui/button";
import { Logo } from "./logo";
import { UnreadDot } from "./unread-dot";

export function MobileTopbar() {
  const t = useTranslations("nav");
  return (
    <header className="sticky top-0 z-20 flex items-center justify-between border-b border-border bg-card/95 px-4 py-3 backdrop-blur lg:hidden">
      <Logo />
      <div className="flex items-center gap-1">
        <Button variant="ghost" size="icon" asChild>
          <Link href="/notifications" aria-label={t("notifications")} className="relative">
            <Bell />
            <span className="absolute -end-0.5 -top-0.5">
              <UnreadDot />
            </span>
          </Link>
        </Button>
        <Button variant="ghost" size="icon" asChild>
          <Link href="/settings" aria-label={t("settings")}>
            <Settings />
          </Link>
        </Button>
      </div>
    </header>
  );
}
