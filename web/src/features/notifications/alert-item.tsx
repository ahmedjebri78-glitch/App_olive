"use client";

import Link from "next/link";
import { Check, Loader2 } from "lucide-react";
import { useTranslations } from "next-intl";
import { DemoBadge } from "@/components/common/demo-badge";
import { AlertSeverityBadge } from "@/components/common/status-badges";
import { useFormat } from "@/components/common/use-format";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import type { Alert } from "@/lib/api/types";
import { cn } from "@/lib/utils";

export function AlertItem({ alert, onMarkRead, pending }: { alert: Alert; onMarkRead: () => void; pending: boolean }) {
  const t = useTranslations("notifications");
  const fmt = useFormat();

  return (
    <Card className={cn("p-4", !alert.is_read && "border-s-4 border-s-critical")}>
      <div className="flex flex-col gap-3 sm:flex-row sm:items-start">
        <div className="min-w-0 flex-1 space-y-2">
          <div className="flex flex-wrap items-center gap-2">
            <AlertSeverityBadge severity={alert.severity} />
            <Badge variant="muted">{alert.category}</Badge>
            <DemoBadge show={alert.is_simulated} />
            <span className="text-xs text-muted-foreground">{fmt.dateTime(alert.created_at)}</span>
          </div>
          <p className={cn("font-medium", alert.is_read && "text-muted-foreground")}>{alert.title}</p>
          <p className="text-sm text-muted-foreground">{alert.description}</p>
          {alert.recommended_action && (
            <p className="rounded-md bg-leaf p-2 text-sm text-primary">
              <span className="font-medium">{t("action")} : </span>
              {alert.recommended_action}
            </p>
          )}
        </div>
        <div className="flex shrink-0 gap-2 sm:flex-col">
          {!alert.is_read && (
            <Button size="sm" variant="outline" onClick={onMarkRead} disabled={pending}>
              {pending ? <Loader2 className="animate-spin" /> : <Check />} {t("markRead")}
            </Button>
          )}
          {alert.tree_id && (
            <Button size="sm" variant="ghost" asChild>
              <Link href={`/trees/${encodeURIComponent(alert.tree_id)}`}>{t("viewTree")}</Link>
            </Button>
          )}
        </div>
      </div>
    </Card>
  );
}
