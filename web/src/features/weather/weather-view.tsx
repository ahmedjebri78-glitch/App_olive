"use client";

import Link from "next/link";
import { MapPin, RefreshCw } from "lucide-react";
import { useTranslations } from "next-intl";
import { PageHeader } from "@/components/common/page-header";
import { QueryView } from "@/components/common/query-view";
import { CardSkeleton, TilesSkeleton } from "@/components/common/skeletons";
import { useFormat } from "@/components/common/use-format";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { cn } from "@/lib/utils";
import { CurrentWeather } from "./current-weather";
import { DailyForecast, HourlyCharts } from "./forecast";
import { useWeather } from "./use-weather";
import { WeatherRisk } from "./weather-risk";

export function WeatherView() {
  const t = useTranslations("weather");
  const tc = useTranslations("common");
  const fmt = useFormat();
  const query = useWeather();

  return (
    <>
      <PageHeader
        title={t("title")}
        description={t("subtitle")}
        actions={
          <Button variant="outline" onClick={() => query.refetch()} disabled={query.isFetching}>
            <RefreshCw className={cn(query.isFetching && "animate-spin")} /> {tc("refresh")}
          </Button>
        }
      />
      <QueryView
        query={query}
        skeleton={
          <div className="space-y-4">
            <CardSkeleton lines={2} />
            <TilesSkeleton count={8} />
          </div>
        }
      >
        {(w) => (
          <div className="space-y-4">
            <Card>
              <CardContent className="flex flex-wrap items-center justify-between gap-3 pt-5">
                <div className="flex items-start gap-3">
                  <span className="rounded-lg bg-leaf p-2 text-primary">
                    <MapPin className="size-5" aria-hidden />
                  </span>
                  <div>
                    <p className="font-semibold">
                      {w.location.name}
                      {w.location.country && `, ${w.location.country}`} · {w.location.farm_name}
                    </p>
                    <p className="text-sm text-muted-foreground" dir="ltr">
                      {t("coordinates", { lat: w.location.latitude.toFixed(5), lon: w.location.longitude.toFixed(5) })}
                    </p>
                    <p className="text-xs text-muted-foreground">{t("source", { date: fmt.dateTime(w.current.observed_at) })}</p>
                  </div>
                </div>
                <Button variant="ghost" size="sm" asChild>
                  <Link href="/nodes">{t("showMap")}</Link>
                </Button>
              </CardContent>
            </Card>
            <CurrentWeather current={w.current} />
            <WeatherRisk weather={w} />
            {w.next_hours.length > 0 && <HourlyCharts hours={w.next_hours} />}
            {w.daily.length > 0 && <DailyForecast days={w.daily} />}
          </div>
        )}
      </QueryView>
    </>
  );
}
