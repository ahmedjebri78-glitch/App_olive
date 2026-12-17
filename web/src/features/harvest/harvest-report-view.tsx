"use client";

import { useQuery } from "@tanstack/react-query";
import { Download, Droplet, FileText, Printer, RefreshCw, Sparkles, Sprout, Trophy, Wheat } from "lucide-react";
import { useLocale, useTranslations } from "next-intl";
import { MetricChart } from "@/components/charts/metric-chart";
import { DemoBadge } from "@/components/common/demo-badge";
import { EmptyState } from "@/components/common/empty-state";
import { QueryView } from "@/components/common/query-view";
import { SimpleMarkdown } from "@/components/common/simple-markdown";
import { StatTile } from "@/components/common/stat-tile";
import { useFormat } from "@/components/common/use-format";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { harvestApi } from "@/lib/api/endpoints";
import { qk } from "@/lib/api/query-keys";
import type { HarvestReport, Language } from "@/lib/api/types";
import { useFarm } from "@/providers/farm-provider";
import { EqualizePlan } from "./equalize-plan";
import { ZoneCard } from "./zone-card";

export function HarvestReportView({ season, hasHarvest, onEnter }: { season: number; hasHarvest: boolean; onEnter: () => void }) {
  const t = useTranslations("harvest");
  const locale = useLocale() as Language;
  const { farmId } = useFarm();
  const query = useQuery({
    queryKey: qk.harvestReport(farmId, season, locale),
    queryFn: () => harvestApi.report(farmId, season, locale),
    enabled: hasHarvest,
    staleTime: Infinity, // the AI analysis is generated once per season and language
    retry: false,
  });

  if (!hasHarvest) {
    return (
      <EmptyState
        icon={Wheat}
        title={t("emptyTitle", { season })}
        description={t("emptyText")}
        action={<Button onClick={onEnter}>{t("tabEnter")}</Button>}
      />
    );
  }
  return (
    <QueryView
      query={query}
      skeleton={
        <div className="space-y-4">
          <p className="flex items-center gap-2 text-sm text-muted-foreground">
            <Sparkles className="size-4 animate-pulse" aria-hidden /> {t("generating")}
          </p>
          <Skeleton className="h-28 rounded-2xl" />
          <Skeleton className="h-64 rounded-2xl" />
        </div>
      }
    >
      {(r) => <Report report={r} onRefresh={() => query.refetch()} refreshing={query.isFetching} />}
    </QueryView>
  );
}

function download(report: HarvestReport) {
  const blob = new Blob([report.markdown], { type: "text/markdown;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `senya-recolte-${report.season}.md`;
  a.click();
  URL.revokeObjectURL(url);
}

function Report({ report: r, onRefresh, refreshing }: { report: HarvestReport; onRefresh: () => void; refreshing: boolean }) {
  const t = useTranslations("harvest");
  const fmt = useFormat();
  const chart = r.zones.map((z) => ({ zone: z.node_code === "—" ? t("noSensor") : z.node_code, oil: z.oil_per_tree_l }));

  return (
    <div className="space-y-4 print:space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <FileText className="size-5 text-secondary" aria-hidden />
          <p className="font-semibold">{t("reportTitle", { season: r.season, farm: r.farm_name })}</p>
          <DemoBadge show={r.is_simulated} />
        </div>
        <div className="flex flex-wrap gap-2 print:hidden">
          <Button variant="outline" size="sm" onClick={onRefresh} disabled={refreshing}>
            <RefreshCw className={refreshing ? "animate-spin" : ""} /> {t("refresh")}
          </Button>
          <Button variant="outline" size="sm" onClick={() => window.print()}>
            <Printer /> {t("print")}
          </Button>
          <Button size="sm" onClick={() => download(r)}>
            <Download /> {t("download")}
          </Button>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
        <StatTile icon={Sprout} label={t("treesHarvested")} value={r.trees_harvested} />
        <StatTile icon={Wheat} label={t("olives")} value={fmt.number(r.total_olives_kg, 0)} unit="kg" />
        <StatTile icon={Droplet} label={t("oil")} value={fmt.number(r.total_oil_liters, 1)} unit="L" />
        <StatTile icon={Trophy} label={t("avgYield")} value={fmt.number(r.avg_oil_yield_pct, 1)} unit="L/100 kg" hint={t("best", { zone: r.best_zone ?? "—" })} />
      </div>

      <Card className="border-secondary/30 bg-gradient-to-br from-leaf/70 to-card">
        <CardHeader className="pb-2">
          <CardTitle className="flex items-center gap-2 text-base">
            <Sparkles className="size-5 text-secondary" aria-hidden /> {r.summary_is_ai ? t("aiSummary") : t("ruleSummary")}
          </CardTitle>
        </CardHeader>
        <CardContent className="text-sm">
          <SimpleMarkdown text={r.summary} />
        </CardContent>
      </Card>

      <Card>
        <CardHeader className="pb-2">
          <CardTitle className="text-base">{t("chartTitle")}</CardTitle>
        </CardHeader>
        <CardContent>
          <MetricChart data={chart} xKey="zone" yKey="oil" color="#315C3B" unit="L" kind="bar" height={220} formatValue={(v) => v.toFixed(1)} />
        </CardContent>
      </Card>

      <EqualizePlan report={r} />

      <div className="grid gap-4 lg:grid-cols-2">
        {r.zones.map((z) => (
          <ZoneCard key={z.node_code} zone={z} best={z.node_code === r.best_zone} />
        ))}
      </div>

      <Card>
        <CardHeader className="pb-2">
          <CardTitle className="text-base">{t("treesTable")}</CardTitle>
        </CardHeader>
        <CardContent className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead className="text-xs text-muted-foreground">
              <tr>
                <th className="py-2 text-start font-medium">#</th>
                <th className="py-2 text-start font-medium">{t("tree")}</th>
                <th className="py-2 text-start font-medium">{t("zone")}</th>
                <th className="py-2 text-end font-medium">{t("olivesKg")}</th>
                <th className="py-2 text-end font-medium">{t("oilL")}</th>
                <th className="py-2 text-end font-medium">{t("yield")}</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border tabular-nums">
              {r.trees.map((tr) => (
                <tr key={tr.tree_id}>
                  <td className="py-1.5 text-muted-foreground">{tr.rank}</td>
                  <td className="py-1.5 font-medium">{tr.tree_code}</td>
                  <td className="py-1.5">{tr.node_code ?? t("noSensor")}</td>
                  <td className="py-1.5 text-end">{fmt.number(tr.olives_kg, 1)}</td>
                  <td className="py-1.5 text-end">{fmt.number(tr.oil_liters, 1)}</td>
                  <td className="py-1.5 text-end">{fmt.number(tr.oil_yield_pct, 1)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </CardContent>
      </Card>
    </div>
  );
}
