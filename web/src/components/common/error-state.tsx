"use client";

import { AlertTriangle, RefreshCw, ServerOff } from "lucide-react";
import { useTranslations } from "next-intl";
import { Button } from "@/components/ui/button";
import { ApiError } from "@/lib/api/client";
import { apiBase } from "@/lib/api/config";
import { cn } from "@/lib/utils";

export function useErrorMessage() {
  const t = useTranslations("errors");
  return (error: unknown): string => {
    if (error instanceof ApiError) {
      if (error.kind === "config") return t("config");
      if (error.kind === "network") return t("network", { url: apiBase() });
      if (error.status === 401) return t("unauthorized");
      if (error.status === 404) return `${t("notFound")} ${error.message}`;
      return t("http", { status: error.status ?? "?", detail: error.message });
    }
    return t("generic");
  };
}

export function ErrorState({
  error,
  onRetry,
  className,
  compact,
}: {
  error: unknown;
  onRetry?: () => void;
  className?: string;
  compact?: boolean;
}) {
  const t = useTranslations("errors");
  const tc = useTranslations("common");
  const message = useErrorMessage()(error);
  const unreachable = error instanceof ApiError && (error.kind === "network" || error.kind === "config");
  const Icon = unreachable ? ServerOff : AlertTriangle;

  return (
    <div
      role="alert"
      className={cn(
        "flex flex-col items-center justify-center gap-3 rounded-xl border border-critical/25 bg-critical-soft/60 text-center",
        compact ? "p-4" : "p-8",
        className,
      )}
    >
      <Icon className="size-8 text-critical" aria-hidden />
      <div className="space-y-1">
        <p className="font-semibold text-foreground">{unreachable ? t("unreachableTitle") : t("title")}</p>
        <p className="max-w-md text-sm text-muted-foreground">{message}</p>
      </div>
      {onRetry && (
        <Button variant="outline" size="sm" onClick={onRetry}>
          <RefreshCw /> {tc("retry")}
        </Button>
      )}
    </div>
  );
}
