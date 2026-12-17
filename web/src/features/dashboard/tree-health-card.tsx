"use client";

import Link from "next/link";
import { useTranslations } from "next-intl";
import { healthColor, useEnumLabel } from "@/components/common/status-badges";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { Farm } from "@/lib/api/types";

export function TreeHealthCard({ farm }: { farm: Farm }) {
  const t = useTranslations("dashboard");
  const tc = useTranslations("common");
  const health = useEnumLabel("health");
  const farmHealth = useEnumLabel("farmHealth");

  const segments = [
    { status: "Healthy" as const, count: farm.healthy_trees_count },
    { status: "Needs Inspection" as const, count: farm.inspection_trees_count },
    { status: "Suspected Disease" as const, count: farm.suspected_disease_trees_count },
  ];
  const total = Math.max(farm.total_trees, 1);
  const tone = farm.health_status === "Good" ? "success" : farm.health_status === "Action Needed" ? "critical" : "warning";

  return (
    <Card>
      <CardHeader className="flex-row items-center justify-between space-y-0">
        <CardTitle>{t("treeHealth")}</CardTitle>
        <Badge variant={tone}>{farmHealth(farm.health_status)}</Badge>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="flex items-end gap-3">
          <span className="text-4xl font-bold tabular-nums text-primary">{farm.health_score}</span>
          <span className="pb-1 text-sm text-muted-foreground">/ 100 · {t("healthScore")}</span>
        </div>
        <div className="flex h-2.5 gap-0.5 overflow-hidden rounded-full bg-muted" aria-hidden>
          {segments.map((s) =>
            s.count ? (
              <div key={s.status} style={{ width: `${(s.count / total) * 100}%`, background: healthColor[s.status] }} />
            ) : null,
          )}
        </div>
        <ul className="grid grid-cols-3 gap-2 text-sm">
          {segments.map((s) => (
            <li key={s.status} className="space-y-0.5">
              <span className="flex items-center gap-1.5 text-xs text-muted-foreground">
                <span className="size-2 rounded-full" style={{ background: healthColor[s.status] }} />
                {health(s.status)}
              </span>
              <span className="text-lg font-semibold tabular-nums">{s.count}</span>
            </li>
          ))}
        </ul>
        <div className="flex items-center justify-between text-sm text-muted-foreground">
          <span>{t("totalTrees", { count: farm.total_trees })}</span>
          <Button variant="link" size="sm" className="h-auto p-0" asChild>
            <Link href="/nodes">{tc("seeDetails")}</Link>
          </Button>
        </div>
      </CardContent>
    </Card>
  );
}
