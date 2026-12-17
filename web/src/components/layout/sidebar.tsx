"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { LogOut } from "lucide-react";
import { useTranslations } from "next-intl";
import { useAuth } from "@/providers/auth-provider";
import { cn } from "@/lib/utils";
import { Logo } from "./logo";
import { accountNav, isActive, mainNav, type NavItem } from "./nav-items";
import { UnreadDot } from "./unread-dot";

function NavLink({ item, pathname }: { item: NavItem; pathname: string }) {
  const t = useTranslations("nav");
  const active = isActive(pathname, item.href);
  const Icon = item.icon;
  return (
    <Link
      href={item.href}
      aria-current={active ? "page" : undefined}
      className={cn(
        "group relative flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-all",
        active ? "bg-white/15 text-white shadow-inner" : "text-white/70 hover:bg-white/10 hover:text-white",
      )}
    >
      {active && <span className="absolute inset-y-2 start-0 w-1 rounded-full bg-[#C7DA74]" aria-hidden />}
      <span
        className={cn(
          "grid size-8 place-items-center rounded-lg transition-colors",
          active ? "bg-[#C7DA74] text-[#1F3A27]" : "bg-white/5 group-hover:bg-white/10",
        )}
      >
        <Icon className="size-[17px]" aria-hidden />
      </span>
      <span className="flex-1">{t(item.key)}</span>
      {item.href === "/notifications" && <UnreadDot />}
    </Link>
  );
}

export function Sidebar() {
  const pathname = usePathname();
  const t = useTranslations("nav");
  const { user, signOut } = useAuth();

  return (
    <aside className="sidebar-surface fixed inset-y-0 start-0 z-30 hidden w-[17rem] flex-col text-white lg:flex">
      <div className="px-5 pb-4 pt-6">
        <Logo tone="light" />
      </div>
      <nav className="flex-1 space-y-1 overflow-y-auto px-3 pb-3" aria-label={t("main")}>
        {mainNav.map((item) => (
          <NavLink key={item.href} item={item} pathname={pathname} />
        ))}
        <div className="mx-3 my-3 border-t border-white/10" />
        {accountNav.map((item) => (
          <NavLink key={item.href} item={item} pathname={pathname} />
        ))}
      </nav>
      <div className="m-3 rounded-2xl bg-white/10 p-3 backdrop-blur">
        {user && (
          <div className="mb-2 flex items-center gap-3">
            <span className="grid size-9 shrink-0 place-items-center rounded-full bg-[#C7DA74] font-bold text-[#1F3A27]">
              {user.full_name.trim().charAt(0).toUpperCase()}
            </span>
            <div className="min-w-0">
              <p className="truncate text-sm font-semibold">{user.full_name}</p>
              <p className="truncate text-xs text-white/60">{user.farm_name}</p>
            </div>
          </div>
        )}
        <button
          type="button"
          onClick={signOut}
          className="flex w-full items-center gap-2 rounded-lg px-2 py-1.5 text-sm text-white/70 transition-colors hover:bg-white/10 hover:text-white"
        >
          <LogOut className="size-4 rtl:rotate-180" /> {t("logout")}
        </button>
      </div>
    </aside>
  );
}
