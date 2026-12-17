"use client";

import { useTranslations } from "next-intl";
import { MetricChart } from "@/components/charts/metric-chart";
import { useFormat } from "@/components/common/use-format";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { WeatherDay, WeatherHourPoint } from "@/lib/api/types";
import { owmIcon } from "./use-weather";

export function HourlyCharts({ hours }: { hours: WeatherHourPoint[] }) {
  const t = useTranslations("weather");
  const ts = useTranslations("sensors");
  const charts = [
    { key: "temperature_c" as const, title: `${ts("temperature")} (°C)`, unit: "°C" },
    { key: "humidity_pct" as const, title: `${ts("humidity")} (%)`, unit: "%" },
    { key: "rain_mm" as const, title: t("rainChart"), unit: "mm", kind: "bar" as const },
  ];
  return (
    <section className="space-y-3">
      <h2 className="text-lg font-semibold">{t("nextHours")}</h2>
      <div className="grid gap-4 md:grid-cols-3">
        {charts.map((c) => (
          <Card key={c.key}>
            <CardHeader className="pb-1">
              <CardTitle className="text-sm">{c.title}</CardTitle>
            </CardHeader>
            <CardContent>
              <MetricChart data={hours} xKey="label" yKey={c.key} color="#315C3B" unit={c.unit} kind={c.kind} height={170} />
            </CardContent>
          </Card>
        ))}
      </div>
    </section>
  );
}

export function DailyForecast({ days }: { days: WeatherDay[] }) {
  const t = useTranslations("weather");
  const ts = useTranslations("sensors");
  const fmt = useFormat();
  return (
    <Card>
      <CardHeader>
        <CardTitle>{t("daily")}</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="-mx-5 overflow-x-auto px-5">
          <table className="w-full min-w-[560px] text-sm">
            <thead>
              <tr className="border-b border-border text-xs text-muted-foreground">
                <th className="py-2 text-start font-medium">{t("day")}</th>
                <th className="py-2 text-start font-medium" />
                <th className="py-2 text-start font-medium">{ts("temperature")}</th>
                <th className="py-2 text-start font-medium">{ts("humidity")}</th>
                <th className="py-2 text-start font-medium">{ts("rainfall")}</th>
                <th className="py-2 text-start font-medium">{t("rainProb")}</th>
                <th className="py-2 text-start font-medium">{ts("windSpeed")}</th>
              </tr>
            </thead>
            <tbody>
              {days.map((d) => (
                <tr key={d.date} className="border-b border-border/60 last:border-0">
                  <td className="py-2 pe-3 font-medium">{fmt.date(`${d.date}T12:00:00`)}</td>
                  <td className="py-2 pe-3">
                    <span className="flex items-center gap-1 capitalize text-muted-foreground">
                      {/* eslint-disable-next-line @next/next/no-img-element -- OpenWeatherMap icon */}
                      {d.icon && <img src={owmIcon(d.icon)} alt="" width={32} height={32} />}
                      {d.description}
                    </span>
                  </td>
                  <td className="py-2 pe-3 tabular-nums" dir="ltr">
                    {fmt.number(d.temp_min_c, 0)}° / {fmt.number(d.temp_max_c, 0)}°
                  </td>
                  <td className="py-2 pe-3 tabular-nums">{fmt.number(d.humidity_avg_pct, 0)} %</td>
                  <td className="py-2 pe-3 tabular-nums">{fmt.number(d.rain_mm)} mm</td>
                  <td className="py-2 pe-3 tabular-nums">{fmt.number(d.rain_probability_pct, 0)} %</td>
                  <td className="py-2 tabular-nums">{fmt.number(d.wind_max_kmh, 0)} km/h</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </CardContent>
    </Card>
  );
}
