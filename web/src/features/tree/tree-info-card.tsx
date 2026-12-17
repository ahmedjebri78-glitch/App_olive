"use client";

import { useTranslations } from "next-intl";
import { DemoBadge } from "@/components/common/demo-badge";
import { HealthBadge } from "@/components/common/status-badges";
import { useFormat } from "@/components/common/use-format";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { TreeDetail } from "@/lib/api/types";

export function TreeInfoCard({ detail }: { detail: TreeDetail }) {
  const t = useTranslations("tree");
  const fmt = useFormat();
  const { tree } = detail;

  const rows: [string, React.ReactNode][] = [
    [t("farm"), detail.farm_name],
    [t("cultivar"), tree.cultivar],
    [t("planted"), tree.planting_year ?? "—"],
    [t("lastInspection"), fmt.dateTime(tree.last_inspection_at)],
    [t("diagnosis"), tree.latest_diagnosis || "—"],
    [
      t("coordinates"),
      <span key="c" dir="ltr" className="tabular-nums">
        {tree.latitude.toFixed(5)}, {tree.longitude.toFixed(5)}
      </span>,
    ],
  ];

  return (
    <Card>
      <CardHeader className="flex-row flex-wrap items-center gap-2 space-y-0">
        <HealthBadge status={tree.health_status} />
        <DemoBadge show={tree.is_simulated} />
      </CardHeader>
      <CardContent className="space-y-5">
        <dl className="grid gap-3 sm:grid-cols-2">
          {rows.map(([k, v]) => (
            <div key={k} className="space-y-0.5">
              <dt className="text-xs text-muted-foreground">{k}</dt>
              <dd className="text-sm font-medium">{v}</dd>
            </div>
          ))}
        </dl>
        <div className="space-y-1.5">
          <CardTitle className="text-sm">{t("notes")}</CardTitle>
          <p className="whitespace-pre-wrap rounded-md bg-muted/60 p-3 text-sm" dir="auto">
            {tree.notes?.trim() || t("noNotes")}
          </p>
        </div>
      </CardContent>
    </Card>
  );
}
