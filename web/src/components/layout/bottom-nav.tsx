"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { MoreHorizontal } from "lucide-react";
import { useTranslations } from "next-intl";
import { cn } from "@/lib/utils";
import { bottomNav, isActive, mainNav } from "./nav-items";

export function BottomNav() {
  const pathname = usePathname();
  const t = useTranslations("nav");
  const pinned = mainNav.filter((i) => bottomNav.includes(i.href));
  const moreActive = !pinned.some((i) => isActive(pathname, i.href));

  const items = [
    ...pinned.map((i) => ({ ...i, active: isActive(pathname, i.href) })),
    { href: "/more", key: "more", icon: MoreHorizontal, active: moreActive },
  ];

  return (
    <nav
      aria-label={t("main")}
      className="fixed inset-x-0 bottom-0 z-30 border-t border-border bg-card/95 pb-[env(safe-area-inset-bottom)] backdrop-blur lg:hidden"
    >
      <ul className="grid grid-cols-5">
        {items.map(({ href, key, icon: Icon, active }) => (
          <li key={href}>
            <Link
              href={href}
              aria-current={active ? "page" : undefined}
              className={cn(
                "flex flex-col items-center gap-1 py-2 text-[11px] font-medium",
                active ? "text-primary" : "text-muted-foreground",
              )}
            >
              <span className={cn("rounded-full px-4 py-1", active && "bg-leaf")}>
                <Icon className="size-5" aria-hidden />
              </span>
              {t(key)}
            </Link>
          </li>
        ))}
      </ul>
    </nav>
  );
}

