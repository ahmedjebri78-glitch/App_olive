"use client";

import {
  Cloud,
  CloudRain,
  Compass,
  Droplets,
  Eye,
  Gauge,
  Sunrise,
  Sunset,
  Thermometer,
  Wind,
} from "lucide-react";
import { useTranslations } from "next-intl";
import { StatTile } from "@/components/common/stat-tile";
import { useFormat } from "@/components/common/use-format";
import { Card, CardContent } from "@/components/ui/card";
import type { WeatherCurrent } from "@/lib/api/types";
import { owmIcon } from "./use-weather";

const compass = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"];

export function CurrentWeather({ current: c }: { current: WeatherCurrent }) {
  const t = useTranslations("weather");
  const ts = useTranslations("sensors");
  const fmt = useFormat();
  const time = (iso?: string | null) =>
    iso ? new Date(iso).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }) : "—";

  return (
    <Card>
      <CardContent className="grid gap-6 pt-5 lg:grid-cols-[260px_1fr]">
        <div className="flex flex-col items-center justify-center gap-1 rounded-xl bg-leaf p-5 text-center">
          <p className="text-xs font-medium text-muted-foreground">{t("now")}</p>
          {c.icon && (
            // eslint-disable-next-line @next/next/no-img-element -- OpenWeatherMap icon
            <img src={owmIcon(c.icon)} alt="" width={80} height={80} className="-my-2" />
          )}
          <p className="text-5xl font-bold tabular-nums text-primary">{fmt.number(c.temperature_c, 0)}°</p>
          <p className="font-medium capitalize">{c.description}</p>
          <p className="text-xs text-muted-foreground">{t("feelsLike", { value: `${fmt.number(c.feels_like_c, 0)}°` })}</p>
          <p className="text-xs text-muted-foreground">
            {t("minMax", { min: `${fmt.number(c.temp_min_c, 0)}°`, max: `${fmt.number(c.temp_max_c, 0)}°` })}
          </p>
        </div>
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 xl:grid-cols-4">
          <StatTile icon={Droplets} label={ts("humidity")} value={fmt.number(c.humidity_pct, 0)} unit="%" tone={c.humidity_pct >= 85 ? "warning" : "default"} />
          <StatTile icon={Thermometer} label={t("dewPoint")} value={fmt.number(c.dew_point_c)} unit="°C" />
          <StatTile icon={Gauge} label={ts("pressure")} value={fmt.number(c.pressure_hpa, 0)} unit="hPa" />
          <StatTile icon={CloudRain} label={t("rain1h")} value={fmt.number(c.rain_1h_mm)} unit="mm" />
          <StatTile icon={Wind} label={ts("windSpeed")} value={fmt.number(c.wind_speed_kmh, 0)} unit="km/h" />
          <StatTile icon={Wind} label={t("gusts")} value={fmt.number(c.wind_gust_kmh, 0)} unit="km/h" />
          <StatTile
            icon={Compass}
            label={t("direction")}
            value={c.wind_direction_deg != null ? compass[Math.round(c.wind_direction_deg / 45) % 8] : "—"}
            unit={c.wind_direction_deg != null ? `${Math.round(c.wind_direction_deg)}°` : undefined}
          />
          <StatTile icon={Cloud} label={t("clouds")} value={fmt.number(c.clouds_pct, 0)} unit="%" />
          <StatTile icon={Eye} label={t("visibility")} value={c.visibility_m != null ? fmt.number(c.visibility_m / 1000) : "—"} unit="km" />
          <StatTile icon={Sunrise} label={t("sunrise")} value={<span dir="ltr">{time(c.sunrise)}</span>} />
          <StatTile icon={Sunset} label={t("sunset")} value={<span dir="ltr">{time(c.sunset)}</span>} />
        </div>
      </CardContent>
    </Card>
  );
}
