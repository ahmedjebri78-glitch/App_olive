"use client";

import Link from "next/link";
import { CloudSun, Droplets, MapPin, Wind } from "lucide-react";
import { useTranslations } from "next-intl";
import { ErrorState } from "@/components/common/error-state";
import { RiskBadge } from "@/components/common/status-badges";
import { useFormat } from "@/components/common/use-format";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { owmIcon, useWeather } from "@/features/weather/use-weather";

export function WeatherCard() {
  const t = useTranslations("weather");
  const tc = useTranslations("common");
  const fmt = useFormat();
  const query = useWeather();

  return (
    <Card>
      <CardHeader className="flex-row items-center justify-between space-y-0">
        <CardTitle className="flex items-center gap-2">
          <CloudSun className="size-5 text-secondary" aria-hidden /> {t("card")}
        </CardTitle>
        <Button variant="link" size="sm" className="h-auto p-0" asChild>
          <Link href="/weather">{tc("seeDetails")}</Link>
        </Button>
      </CardHeader>
      <CardContent>
        {query.isPending ? (
          <Skeleton className="h-24" />
        ) : query.isError ? (
          <ErrorState error={query.error} onRetry={() => query.refetch()} compact />
        ) : (
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div className="flex items-center gap-3">
              {query.data.current.icon && (
                // eslint-disable-next-line @next/next/no-img-element -- OpenWeatherMap icon
                <img src={owmIcon(query.data.current.icon)} alt="" width={56} height={56} />
              )}
              <div>
                <p className="text-3xl font-bold tabular-nums text-primary">{fmt.number(query.data.current.temperature_c, 0)}°C</p>
                <p className="text-sm capitalize text-muted-foreground">{query.data.current.description}</p>
              </div>
            </div>
            <div className="space-y-1 text-sm">
              <p className="flex items-center gap-1.5">
                <MapPin className="size-4 text-secondary" /> {query.data.location.name}
              </p>
              <p className="flex items-center gap-1.5">
                <Droplets className="size-4 text-secondary" /> {fmt.number(query.data.current.humidity_pct, 0)} %
              </p>
              <p className="flex items-center gap-1.5">
                <Wind className="size-4 text-secondary" /> {fmt.number(query.data.current.wind_speed_kmh, 0)} km/h
              </p>
            </div>
            <div className="space-y-1 text-center">
              <p className="text-xs text-muted-foreground">{t("riskFromWeather")}</p>
              <p className="text-2xl font-bold tabular-nums">{Math.round(query.data.risk.risk_score)}</p>
              <RiskBadge level={query.data.risk.risk_level} />
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
