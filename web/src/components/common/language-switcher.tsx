"use client";

import { useTransition } from "react";
import { useRouter } from "next/navigation";
import { useLocale } from "next-intl";
import { locales, type Locale } from "@/i18n/config";
import { persistLocale } from "@/i18n/set-locale";
import { cn } from "@/lib/utils";

const labels: Record<Locale, string> = { fr: "Français", ar: "العربية", en: "English" };

/** Compact FR / AR toggle. Calls onChange after the switch (e.g. to sync the profile). */
export function LanguageSwitcher({
  className,
  onChange,
  size = "sm",
}: {
  className?: string;
  onChange?: (locale: Locale) => void;
  size?: "sm" | "lg";
}) {
  const current = useLocale();
  const router = useRouter();
  const [pending, startTransition] = useTransition();

  const select = (locale: Locale) => {
    if (locale === current) return;
    persistLocale(locale);
    startTransition(() => router.refresh());
    onChange?.(locale);
  };

  return (
    <div
      role="radiogroup"
      className={cn("inline-flex rounded-md border border-border bg-card p-1", pending && "opacity-60", className)}
    >
      {locales.map((l) => (
        <button
          key={l}
          type="button"
          role="radio"
          aria-checked={current === l}
          lang={l}
          onClick={() => select(l)}
          className={cn(
            "rounded-sm font-medium transition-colors",
            size === "sm" ? "px-3 py-1 text-xs" : "px-5 py-2 text-sm",
            current === l ? "bg-primary text-primary-foreground" : "text-muted-foreground hover:bg-leaf",
          )}
        >
          {labels[l]}
        </button>
      ))}
    </div>
  );
}
