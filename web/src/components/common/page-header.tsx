"use client";

import { usePathname } from "next/navigation";
import type { LucideIcon } from "lucide-react";
import { accountNav, isActive, mainNav } from "@/components/layout/nav-items";
import { cn } from "@/lib/utils";

/** Page title with the section's icon (taken from the navigation) in a gradient tile. */
export function PageHeader({
  title,
  description,
  badges,
  actions,
  icon,
  className,
}: {
  title: string;
  description?: string;
  badges?: React.ReactNode;
  actions?: React.ReactNode;
  icon?: LucideIcon;
  className?: string;
}) {
  const pathname = usePathname();
  const Icon = icon ?? [...mainNav, ...accountNav].find((i) => isActive(pathname, i.href))?.icon;

  return (
    <div className={cn("mb-6 flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between", className)}>
      <div className="flex items-start gap-3.5">
        {Icon && (
          <span className="grid size-12 shrink-0 place-items-center rounded-2xl bg-gradient-to-br from-secondary to-primary text-white shadow-md shadow-primary/20">
            <Icon className="size-6" aria-hidden />
          </span>
        )}
        <div className="space-y-1">
          <div className="flex flex-wrap items-center gap-2">
            <h1 className="text-2xl font-extrabold tracking-tight text-foreground sm:text-[1.7rem]">{title}</h1>
            {badges}
          </div>
          {description && <p className="text-sm text-muted-foreground">{description}</p>}
        </div>
      </div>
      {actions && <div className="flex flex-wrap gap-2">{actions}</div>}
    </div>
  );
}
