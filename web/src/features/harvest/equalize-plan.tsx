"use client";

import { ArrowRight, Droplets, Scale, Shovel, Sprout, Target, TrendingUp, Waves, type LucideIcon } from "lucide-react";
import { useTranslations } from "next-intl";
import { StatTile } from "@/components/common/stat-tile";
import { useFormat } from "@/components/common/use-format";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import type { HarvestReport } from "@/lib/api/types";

const icons: Record<string, LucideIcon> = {
  water: Droplets,
  drainage: Shovel,
  salinity: Waves,
  fungal: Sprout,
  disease: Sprout,
  harvest_timing: TrendingUp,
};

/** Bring every tree to the level of the best ones: what each weaker tree lacks and what to do. */
export function EqualizePlan({ report: r }: { report: HarvestReport }) {
  const t = useTranslations("harvest");
  const fmt = useFormat();

  return (
    <Card className="break-inside-avoid">
      <CardHeader>
        <CardTitle className="flex items-center gap-2 text-base">
          <Scale className="size-5 text-secondary" aria-hidden /> {t("planTitle")}
        </CardTitle>
        <CardDescription>{t("planText")}</CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
          <StatTile
            icon={Scale}
            label={t("uniformity")}
            value={fmt.number(r.uniformity_pct, 0)}
            unit="%"
            tone={r.uniformity_pct < 75 ? "warning" : "default"}
            hint={t("uniformityHint")}
          />
          <StatTile icon={Target} label={t("target")} value={fmt.number(r.target_oil_per_tree_l, 1)} unit={t("perTreeUnit")} hint={t("targetHint")} />
          <StatTile icon={TrendingUp} label={t("gain")} value={`+${fmt.number(r.potential_gain_l, 1)}`} unit="L" hint={t("gainHint", { n: r.plans.length })} />
        </div>

        {r.plans.length === 0 ? (
          <p className="rounded-lg bg-leaf p-3 text-sm text-primary">{t("allEqual")}</p>
        ) : (
          <div className="grid gap-3 lg:grid-cols-2">
            {r.plans.map((p) => (
              <div key={p.tree_id} className="space-y-3 rounded-xl border border-border/70 p-4">
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <p className="font-semibold">{p.tree_code}</p>
                    <p className="text-xs text-muted-foreground">{p.node_code ?? t("noSensor")}</p>
                  </div>
                  <p className="flex items-center gap-1.5 text-sm font-semibold tabular-nums" dir="ltr">
                    {fmt.number(p.oil_liters, 1)} L <ArrowRight className="size-4 text-secondary" aria-hidden />
                    <span className="text-primary">{fmt.number(p.target_oil_liters, 1)} L</span>
                  </p>
                </div>
                <div className="space-y-1">
                  <div className="h-2 overflow-hidden rounded-full bg-muted" aria-hidden>
                    <div
                      className="h-full rounded-full"
                      style={{ width: `${Math.min(100, p.level_pct)}%`, background: p.level_pct >= 80 ? "#E5A52B" : "#D9534F" }}
                    />
                  </div>
                  <p className="text-xs text-muted-foreground">{t("level", { pct: fmt.number(p.level_pct, 0), gap: fmt.number(p.gap_liters, 1) })}</p>
                </div>
                <ul className="space-y-2">
                  {p.items.map((it) => {
                    const Icon = icons[it.code] ?? Sprout;
                    return (
                      <li key={it.code} className="space-y-1 rounded-lg bg-muted/50 p-2.5 text-sm" dir="auto">
                        <p className="flex gap-2 font-medium">
                          <Icon className="mt-0.5 size-4 shrink-0 text-secondary" aria-hidden /> {it.lacking}
                        </p>
                        <p className="ps-6 text-muted-foreground">{it.action}</p>
                      </li>
                    );
                  })}
                </ul>
              </div>
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
