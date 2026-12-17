"use client";

import Link from "next/link";
import { useTranslations } from "next-intl";
import { DemoBadge } from "@/components/common/demo-badge";
import { RiskBadge, riskColor } from "@/components/common/status-badges";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { RiskAssessment } from "@/lib/api/types";

export function RiskCard({ risk }: { risk: RiskAssessment }) {
  const t = useTranslations("dashboard");
  const tc = useTranslations("common");
  return (
    <Card>
      <CardHeader className="flex-row items-center justify-between space-y-0">
        <CardTitle>{t("risk")}</CardTitle>
        <div className="flex gap-2">
          <DemoBadge show={risk.is_demo_mode} />
          <RiskBadge level={risk.risk_level} />
        </div>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="flex items-end gap-3">
          <span className="text-4xl font-bold tabular-nums" style={{ color: riskColor[risk.risk_level] }}>
            {Math.round(risk.risk_score)}
          </span>
          <span className="pb-1 text-sm text-muted-foreground">/ 100 · {t("riskScore")}</span>
        </div>
        <div className="h-2.5 overflow-hidden rounded-full bg-muted" aria-hidden>
          <div
            className="h-full rounded-full"
            style={{ width: `${risk.risk_score}%`, background: riskColor[risk.risk_level] }}
          />
        </div>
        {risk.disease_categories_at_risk.length > 0 && (
          <div className="space-y-2">
            <p className="text-xs font-medium text-muted-foreground">{t("atRisk")}</p>
            <div className="flex flex-wrap gap-1.5">
              {risk.disease_categories_at_risk.slice(0, 4).map((d) => (
                <Badge key={d} variant="outline">
                  {d}
                </Badge>
              ))}
            </div>
          </div>
        )}
        <div className="text-end">
          <Button variant="link" size="sm" className="h-auto p-0" asChild>
            <Link href="/risk">{tc("seeDetails")}</Link>
          </Button>
        </div>
      </CardContent>
    </Card>
  );
}
