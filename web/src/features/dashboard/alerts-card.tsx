"use client";

import Link from "next/link";
import { BellOff } from "lucide-react";
import { useTranslations } from "next-intl";
import { EmptyState } from "@/components/common/empty-state";
import { AlertSeverityBadge } from "@/components/common/status-badges";
import { useFormat } from "@/components/common/use-format";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { Alert } from "@/lib/api/types";

export function AlertsCard({ alerts, unread }: { alerts: Alert[]; unread: number }) {
  const t = useTranslations("dashboard");
  const tc = useTranslations("common");
  const fmt = useFormat();

  return (
    <Card>
      <CardHeader className="flex-row items-center justify-between space-y-0">
        <div className="flex items-center gap-2">
          <CardTitle>{t("recentAlerts")}</CardTitle>
          <Badge variant={unread ? "critical" : "muted"}>{t("unread", { count: unread })}</Badge>
        </div>
        <Button variant="link" size="sm" className="h-auto p-0" asChild>
          <Link href="/notifications">{tc("viewAll")}</Link>
        </Button>
      </CardHeader>
      <CardContent>
        {alerts.length === 0 ? (
          <EmptyState icon={BellOff} title={t("noAlerts")} className="p-6" />
        ) : (
          <ul className="divide-y divide-border">
            {alerts.slice(0, 4).map((a) => (
              <li key={a.alert_id} className="flex items-start gap-3 py-3 first:pt-0 last:pb-0">
                <span className={`mt-1.5 size-2 shrink-0 rounded-full ${a.is_read ? "bg-transparent" : "bg-critical"}`} />
                <div className="min-w-0 flex-1 space-y-1">
                  <div className="flex flex-wrap items-center gap-2">
                    <p className="truncate text-sm font-medium">{a.title}</p>
                    <AlertSeverityBadge severity={a.severity} />
                  </div>
                  <p className="line-clamp-2 text-xs text-muted-foreground">{a.description}</p>
                  <p className="text-xs text-muted-foreground">{fmt.relative(a.created_at)}</p>
                </div>
              </li>
            ))}
          </ul>
        )}
      </CardContent>
    </Card>
  );
}
