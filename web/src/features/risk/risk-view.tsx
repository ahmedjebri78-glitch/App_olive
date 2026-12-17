"use client";

import { useQuery } from "@tanstack/react-query";
import { ClipboardCheck, Info, RefreshCw } from "lucide-react";
import { useTranslations } from "next-intl";
import { MetricChart } from "@/components/charts/metric-chart";
import { DemoBadge } from "@/components/common/demo-badge";
import { PageHeader } from "@/components/common/page-header";
import { QueryView } from "@/components/common/query-view";
import { CardSkeleton } from "@/components/common/skeletons";
import { RiskBadge } from "@/components/common/status-badges";
import { useFormat } from "@/components/common/use-format";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { InfoList } from "@/components/common/info-list";
import { riskApi } from "@/lib/api/endpoints";
import { qk } from "@/lib/api/query-keys";
import { cn } from "@/lib/utils";
import { useFarm } from "@/providers/farm-provider";
import { FactorsList } from "./factors-list";
import { RiskGauge } from "./risk-gauge";

export function RiskView() {
  const t = useTranslations("risk");
  const tc = useTranslations("common");
  const fmt = useFormat();
  const { farmId } = useFarm();
  const query = useQuery({ queryKey: qk.risk(farmId), queryFn: () => riskApi.assessment(farmId) });

  return (
    <>
      <PageHeader
        title={t("title")}
        description={t("subtitle")}
        badges={query.data && <DemoBadge show={query.data.is_demo_mode} />}
        actions={
          <Button variant="outline" onClick={() => query.refetch()} disabled={query.isFetching}>
            <RefreshCw className={cn(query.isFetching && "animate-spin")} /> {tc("refresh")}
          </Button>
        }
      />
      <QueryView
        query={query}
        skeleton={
          <div className="grid gap-4 lg:grid-cols-3">
            <CardSkeleton lines={5} />
            <CardSkeleton lines={6} className="lg:col-span-2" />
          </div>
        }
      >
        {(risk) => (
          <div className="space-y-4">
            <div className="grid gap-4 lg:grid-cols-3">
              <Card>
                <CardHeader>
                  <CardTitle>{t("score")}</CardTitle>
                  <CardDescription>{tc("updatedAt", { date: fmt.dateTime(risk.created_at) })}</CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  <RiskGauge score={risk.risk_score} level={risk.risk_level} label={t("score")} />
                  <div className="flex items-center justify-center gap-2">
                    <span className="text-sm text-muted-foreground">{t("level")}</span>
                    <RiskBadge level={risk.risk_level} />
                  </div>
                  {risk.disease_categories_at_risk.length > 0 && (
                    <div className="space-y-2">
                      <p className="text-xs font-medium text-muted-foreground">{t("categories")}</p>
                      <div className="flex flex-wrap gap-1.5">
                        {risk.disease_categories_at_risk.map((d) => (
                          <Badge key={d} variant="outline">{d}</Badge>
                        ))}
                      </div>
                    </div>
                  )}
                </CardContent>
              </Card>

              <Card className="lg:col-span-2">
                <CardHeader>
                  <CardTitle>{t("factors")}</CardTitle>
                </CardHeader>
                <CardContent>
                  <FactorsList factors={risk.contributing_factors} />
                </CardContent>
              </Card>
            </div>

            <Card>
              <CardHeader>
                <CardTitle>{t("forecast")}</CardTitle>
                <CardDescription>{t("forecastScore")} (0–100)</CardDescription>
              </CardHeader>
              <CardContent>
                {risk.short_term_forecast.length ? (
                  <MetricChart
                    data={risk.short_term_forecast}
                    xKey="day_label"
                    yKey="risk_score"
                    color="#315C3B"
                    kind="bar"
                    domain={[0, 100]}
                    formatValue={(v) => String(Math.round(v))}
                  />
                ) : (
                  <p className="text-sm text-muted-foreground">{t("noForecast")}</p>
                )}
              </CardContent>
            </Card>

            <InfoList
              title={t("actions")}
              items={risk.recommended_monitoring_actions}
              icon={<ClipboardCheck className="size-4 text-secondary" />}
            />

            <div className="flex gap-3 rounded-xl border border-border bg-leaf/50 p-4 text-sm">
              <Info className="mt-0.5 size-4 shrink-0 text-primary" aria-hidden />
              <div className="space-y-1">
                <p className="font-medium text-primary">{t("disclaimer")}</p>
                <p className="text-muted-foreground">{risk.scientific_disclaimer}</p>
                <p className="text-xs text-muted-foreground">{t("model", { mode: risk.model_mode })}</p>
              </div>
            </div>
          </div>
        )}
      </QueryView>
    </>
  );
}
