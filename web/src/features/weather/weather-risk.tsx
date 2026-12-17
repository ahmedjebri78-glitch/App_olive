"use client";

import Link from "next/link";
import { Info } from "lucide-react";
import { useTranslations } from "next-intl";
import { useEnumLabel, RiskBadge } from "@/components/common/status-badges";
import { useFormat } from "@/components/common/use-format";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { FactorsList } from "@/features/risk/factors-list";
import { RiskGauge } from "@/features/risk/risk-gauge";
import type { Weather } from "@/lib/api/types";

export function WeatherRisk({ weather }: { weather: Weather }) {
  const t = useTranslations("weather");
  const tr = useTranslations("risk");
  const ts = useTranslations("sensors");
  const stage = useEnumLabel("growthStage");
  const fmt = useFormat();
  const { risk, risk_inputs: i } = weather;

  const inputs: [string, string][] = [
    [ts("temperature"), `${fmt.number(i.temperature_c)} °C`],
    [ts("humidity"), `${fmt.number(i.humidity_pct, 0)} %`],
    [t("rain72h"), `${fmt.number(i.rainfall_mm_72h)} mm`],
    [t("wetHours"), `${fmt.number(i.leaf_wetness_hours, 0)} h`],
    [
      ts("soilMoisture"),
      `${fmt.number(i.soil_moisture_pct, 0)} % (${i.soil_moisture_source === "farm_sensor" ? t("soilSensor") : t("soilDefault")})`,
    ],
    [t("stage"), stage(i.growth_stage)],
  ];

  return (
    <Card>
      <CardHeader className="flex-row flex-wrap items-start justify-between gap-2 space-y-0">
        <div className="space-y-1">
          <CardTitle>{t("riskTitle")}</CardTitle>
          <CardDescription>{t("riskSubtitle")}</CardDescription>
        </div>
        <Button variant="outline" size="sm" asChild>
          <Link href="/risk">{t("openRisk")}</Link>
        </Button>
      </CardHeader>
      <CardContent className="space-y-6">
        <div className="grid gap-6 lg:grid-cols-[240px_1fr_1fr]">
          <div className="space-y-3">
            <RiskGauge score={risk.risk_score} level={risk.risk_level} label={tr("score")} />
            <div className="flex justify-center">
              <RiskBadge level={risk.risk_level} />
            </div>
            {risk.disease_categories_at_risk.length > 0 && (
              <div className="flex flex-wrap justify-center gap-1.5">
                {risk.disease_categories_at_risk.map((d) => (
                  <Badge key={d} variant="outline">{d}</Badge>
                ))}
              </div>
            )}
          </div>
          <div className="space-y-2">
            <p className="text-sm font-medium">{t("inputs")}</p>
            <dl className="divide-y divide-border rounded-lg border border-border">
              {inputs.map(([k, v]) => (
                <div key={k} className="flex justify-between gap-3 px-3 py-2 text-sm">
                  <dt className="text-muted-foreground">{k}</dt>
                  <dd className="text-end font-medium">{v}</dd>
                </div>
              ))}
            </dl>
          </div>
          <div className="space-y-2">
            <p className="text-sm font-medium">{tr("factors")}</p>
            <FactorsList factors={risk.contributing_factors} />
          </div>
        </div>
        <div className="flex gap-3 rounded-xl bg-leaf/60 p-3 text-xs text-muted-foreground">
          <Info className="mt-0.5 size-4 shrink-0 text-primary" aria-hidden />
          <p>{risk.scientific_disclaimer}</p>
        </div>
      </CardContent>
    </Card>
  );
}
