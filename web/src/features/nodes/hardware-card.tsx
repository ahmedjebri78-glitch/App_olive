"use client";

import { Cpu } from "lucide-react";
import { useTranslations } from "next-intl";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { apiBase } from "@/lib/api/config";

const sensors = [
  { key: "soil", models: "Capacitive v1.2 · YL-69", pin: "ADC · PA0 (10)", range: "0–4095 → 0–100 %" },
  { key: "ec", models: "Soil EC sensor", pin: "ADC · PB4 (40) → PA4 (14)", range: "0–8 dS/m (25 °C)" },
  { key: "temp", models: "DS18B20", pin: "1-Wire · PB0 (18)", range: "−55…125 °C · 0,0625 °C" },
  { key: "air", models: "SHT40 · AHT20", pin: "I2C · PB6 (42) / PB7 (43)", range: "−40…125 °C · 0–100 % HR" },
] as const;

const example = `{
  "node_code": "PCB-01",
  "soil_moisture_adc": 2150,
  "ec_adc": 1300,
  "soil_temperature_c": 19.4,
  "air_temperature_c": 22.8,
  "air_humidity_pct": 61.5
}`;

/** How the PCB talks to the platform: pins, values and the endpoint the gateway posts to. */
export function HardwareCard() {
  const t = useTranslations("nodes");
  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2 text-base">
          <Cpu className="size-5 text-secondary" aria-hidden /> {t("hwTitle")}
        </CardTitle>
        <CardDescription>{t("hwText")}</CardDescription>
      </CardHeader>
      <CardContent className="grid gap-4 lg:grid-cols-2">
        <ul className="space-y-3 lg:col-span-2">
          {sensors.map((x) => (
            <li key={x.key} className="rounded-xl border border-border/70 p-3">
              <div className="flex flex-wrap items-baseline justify-between gap-2">
                <p className="font-semibold">{t(`sensorsInfo.${x.key}.name`)}</p>
                <p className="font-mono text-xs text-muted-foreground" dir="ltr">
                  {x.models} · {x.pin}
                </p>
              </div>
              <p className="mt-1 text-xs text-muted-foreground">
                {t("valuesLabel")} <span dir="ltr">{x.range}</span> — {t(`sensorsInfo.${x.key}.values`)}
              </p>
              <p className="mt-1.5 text-sm">
                <span className="font-medium text-primary">{t("usedLabel")}</span> {t(`sensorsInfo.${x.key}.used`)}
              </p>
            </li>
          ))}
        </ul>
        <div className="space-y-2 lg:col-span-2">
          <p className="text-xs text-muted-foreground">{t("hwApi")}</p>
          <pre className="overflow-x-auto rounded-lg bg-[#1f2b22] p-3 text-xs leading-relaxed text-[#d8e8cf]" dir="ltr">
            {`POST ${apiBase()}/api/nodes/readings\n${example}`}
          </pre>
        </div>
      </CardContent>
    </Card>
  );
}
