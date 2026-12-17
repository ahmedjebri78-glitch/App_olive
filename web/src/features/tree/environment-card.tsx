"use client";

import Link from "next/link";
import { Cpu, Droplets, Sprout, Thermometer, ThermometerSun, type LucideIcon } from "lucide-react";
import { useTranslations } from "next-intl";
import { DemoBadge } from "@/components/common/demo-badge";
import { RiskBadge } from "@/components/common/status-badges";
import { useFormat } from "@/components/common/use-format";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { RiskLevel, TreeDetail } from "@/lib/api/types";

const items: { key: string; icon: LucideIcon; unit: string; msg: string }[] = [
  { key: "temperature_c", icon: Thermometer, unit: "°C", msg: "airTemp" },
  { key: "humidity_pct", icon: Droplets, unit: "%", msg: "humidity" },
  { key: "soil_moisture_pct", icon: Sprout, unit: "%", msg: "soilMoisture" },
  { key: "soil_temperature_c", icon: ThermometerSun, unit: "°C", msg: "soilTemp" },
];

/** Weather API at the farm + the soil node placed between this tree and its neighbours. */
export function EnvironmentCard({ env }: { env: TreeDetail["environmental_context"] }) {
  const t = useTranslations("tree");
  const tn = useTranslations("nodes");
  const fmt = useFormat();
  const available = items.filter((i) => typeof env[i.key] === "number");
  const nodeCode = typeof env.node_code === "string" ? env.node_code : null;

  return (
    <Card>
      <CardHeader className="flex-row items-center justify-between space-y-0">
        <CardTitle className="text-sm">{t("environment")}</CardTitle>
        <DemoBadge show={!!env.is_simulated} />
      </CardHeader>
      <CardContent className="space-y-3">
        {available.length === 0 ? (
          <p className="text-sm text-muted-foreground">{t("noEnvironment")}</p>
        ) : (
          <ul className="grid grid-cols-2 gap-3">
            {available.map((i) => (
              <li key={i.key} className="rounded-md bg-muted/60 p-2.5">
                <p className="flex items-center gap-1 text-xs text-muted-foreground">
                  <i.icon className="size-3.5" aria-hidden /> {tn(i.msg)}
                </p>
                <p className="font-semibold tabular-nums">
                  {fmt.number(env[i.key] as number)} <span className="text-xs font-normal text-muted-foreground">{i.unit}</span>
                </p>
              </li>
            ))}
          </ul>
        )}
        <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-muted-foreground">
          {typeof env.weather_risk === "string" && (
            <span className="flex items-center gap-1.5">
              {tn("diseaseRisk")} <RiskBadge level={env.weather_risk as RiskLevel} />
            </span>
          )}
          {nodeCode ? (
            <Link href="/nodes" className="flex items-center gap-1 text-primary hover:underline">
              <Cpu className="size-3.5" aria-hidden /> {nodeCode}
            </Link>
          ) : (
            <span>{t("noNode")}</span>
          )}
        </div>
      </CardContent>
    </Card>
  );
}
