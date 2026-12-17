"use client";

import { useTranslations } from "next-intl";
import { useEnumLabel } from "@/components/common/status-badges";
import { Badge } from "@/components/ui/badge";
import type { RiskFactor } from "@/lib/api/types";

const impactVariant = { Low: "success", Moderate: "warning", High: "critical" } as const;
const impactColor = { Low: "#6D984B", Moderate: "#E5A52B", High: "#D9534F" } as const;

export function FactorsList({ factors }: { factors: RiskFactor[] }) {
  const t = useTranslations("risk");
  const impact = useEnumLabel("impact");
  if (!factors.length) return <p className="text-sm text-muted-foreground">{t("noFactors")}</p>;

  return (
    <ul className="space-y-4">
      {[...factors]
        .sort((a, b) => b.contribution_score - a.contribution_score)
        .map((f) => (
          <li key={f.factor_name} className="space-y-1.5">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <span className="text-sm font-medium">
                {f.factor_name} <span className="font-normal text-muted-foreground">· {f.current_value}</span>
              </span>
              <Badge variant={impactVariant[f.impact_level] ?? "muted"}>{impact(f.impact_level)}</Badge>
            </div>
            <div className="flex items-center gap-2">
              <div className="h-2 flex-1 overflow-hidden rounded-full bg-muted" aria-hidden>
                <div
                  className="h-full rounded-full"
                  style={{ width: `${f.contribution_score}%`, background: impactColor[f.impact_level] ?? "#6D984B" }}
                />
              </div>
              <span className="w-10 text-end text-xs tabular-nums text-muted-foreground">
                {Math.round(f.contribution_score)}
              </span>
            </div>
            <p className="text-xs text-muted-foreground">{f.explanation}</p>
          </li>
        ))}
    </ul>
  );
}
