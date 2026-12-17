"use client";

import { AlertTriangle, Trophy } from "lucide-react";
import { useTranslations } from "next-intl";
import { useFormat } from "@/components/common/use-format";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { ZoneReport } from "@/lib/api/types";
import { cn } from "@/lib/utils";

/** One zone = the 4 trees around a sensor: its oil, its season conditions and why it gave less than the best. */
export function ZoneCard({ zone: z, best }: { zone: ZoneReport; best: boolean }) {
  const t = useTranslations("harvest");
  const fmt = useFormat();
  const c = z.conditions;
  const name = z.node_code === "—" ? t("noSensor") : z.node_code;
  const stats: [string, string][] = [
    [t("cMoisture"), c.soil_moisture_avg != null ? `${fmt.number(c.soil_moisture_avg, 0)} %` : "—"],
    [t("cDry"), c.dry_days_pct != null ? `${fmt.number(c.dry_days_pct, 0)} %` : "—"],
    [t("cWet"), c.wet_days_pct != null ? `${fmt.number(c.wet_days_pct, 0)} %` : "—"],
    [t("cEc"), c.ec25_avg != null ? `${fmt.number(c.ec25_avg, 1)} dS/m` : "—"],
    [t("cHot"), c.hot_days != null ? String(c.hot_days) : "—"],
    [t("cHumid"), c.humid_days != null ? String(c.humid_days) : "—"],
  ];

  return (
    <Card className={cn("break-inside-avoid", best && "border-secondary ring-2 ring-secondary/25")}>
      <CardHeader className="flex-row items-start justify-between space-y-0 pb-3">
        <div className="space-y-1">
          <CardTitle className="flex items-center gap-2 text-base">
            <span className="grid size-7 place-items-center rounded-full bg-primary text-xs text-primary-foreground">{z.rank}</span>
            {name}
            {best && (
              <Badge variant="success">
                <Trophy aria-hidden /> {t("bestBadge")}
              </Badge>
            )}
          </CardTitle>
          <p className="text-xs text-muted-foreground">{z.tree_codes.join(", ")}</p>
        </div>
        <div className="text-end">
          <p className="text-xl font-semibold tabular-nums text-primary">{fmt.number(z.oil_per_tree_l, 1)} L</p>
          <p className="text-xs text-muted-foreground">{t("perTree")}</p>
        </div>
      </CardHeader>
      <CardContent className="space-y-3">
        <div className="space-y-1">
          <div className="flex justify-between text-xs text-muted-foreground">
            <span>{t("vsBest")}</span>
            <span className="tabular-nums">
              {fmt.number(z.vs_best_pct, 0)} % · {t("yieldShort", { v: fmt.number(z.oil_yield_pct, 1) })}
            </span>
          </div>
          <div className="h-2 overflow-hidden rounded-full bg-muted" aria-hidden>
            <div
              className="h-full rounded-full"
              style={{ width: `${Math.min(100, z.vs_best_pct)}%`, background: z.vs_best_pct >= 95 ? "#3F8F4E" : z.vs_best_pct >= 80 ? "#E5A52B" : "#D9534F" }}
            />
          </div>
        </div>

        <dl className="grid grid-cols-3 gap-2 text-xs">
          {stats.map(([label, value]) => (
            <div key={label} className="rounded-md bg-muted/50 p-2">
              <dt className="text-muted-foreground">{label}</dt>
              <dd className="font-semibold tabular-nums">{value}</dd>
            </div>
          ))}
        </dl>
        {z.disease_scans > 0 && <p className="text-xs text-muted-foreground">{t("scans", { count: z.disease_scans })}</p>}

        {z.reasons.length > 0 && (
          <div className="space-y-2">
            <p className="text-sm font-medium">{t("whyLess")}</p>
            <ul className="space-y-1.5">
              {z.reasons.map((reason) => (
                <li key={reason.code} className="flex gap-2 rounded-lg bg-warning-soft/70 p-2.5 text-sm text-[#6b4a0a]" dir="auto">
                  <AlertTriangle className="mt-0.5 size-4 shrink-0" aria-hidden /> {reason.message}
                </li>
              ))}
            </ul>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
