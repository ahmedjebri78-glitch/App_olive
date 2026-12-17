"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { AlertTriangle, Bot, ClipboardCheck, ScanLine, TreeDeciduous } from "lucide-react";
import { useTranslations } from "next-intl";
import { DemoBadge } from "@/components/common/demo-badge";
import { EmptyState } from "@/components/common/empty-state";
import { PageHeader } from "@/components/common/page-header";
import { CardSkeleton } from "@/components/common/skeletons";
import { useSeverityLabel } from "@/components/common/status-badges";
import { useFormat } from "@/components/common/use-format";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { DiseaseAnalysis } from "@/lib/api/types";
import { AnalysisImage } from "./analysis-image";
import { InfoList } from "@/components/common/info-list";
import { loadResult } from "./result-store";
import { ScanExplanation } from "./scan-explanation";

export function ResultView({ id }: { id: string }) {
  const [state, setState] = useState<{ analysis: DiseaseAnalysis; imageUrl?: string } | null | undefined>();
  useEffect(() => setState(loadResult(id)), [id]);

  if (state === undefined) return <CardSkeleton lines={6} />;
  if (state === null) return <ResultMissing />;
  return <ResultContent analysis={state.analysis} imageUrl={state.imageUrl} />;
}

function ResultMissing() {
  const t = useTranslations("result");
  return (
    <EmptyState
      icon={ScanLine}
      title={t("notFoundTitle")}
      description={t("notFoundText")}
      action={
        <div className="flex gap-2">
          <Button asChild>
            <Link href="/scan">{t("newScan")}</Link>
          </Button>
          <Button variant="outline" asChild>
            <Link href="/history">{t("openHistory")}</Link>
          </Button>
        </div>
      }
    />
  );
}

function ResultContent({ analysis: a, imageUrl }: { analysis: DiseaseAnalysis; imageUrl?: string }) {
  const t = useTranslations("result");
  const ts = useTranslations("scan");
  const severity = useSeverityLabel();
  const fmt = useFormat();

  const diseaseKey = a.demo_sample_key ? `samples.${a.demo_sample_key}` : "";
  const diseaseName = diseaseKey && ts.has(diseaseKey) ? ts(diseaseKey) : a.predicted_disease;
  const askPrompt = t("askPrompt", {
    disease: diseaseName,
    confidence: Math.round(a.confidence_percent),
    part: ts(`parts.${a.plant_part}`).toLowerCase(),
  });
  const confidenceColor =a.is_uncertain || a.is_unknown_class ? "#E5A52B" : "#6D984B";

  return (
    <>
      <PageHeader
        title={t("title")}
        description={fmt.dateTime(a.created_at)}
        badges={<DemoBadge show={a.is_demo_mode} />}
        actions={
          <>
            <Button asChild>
              <Link href={`/assistant?analysis=${encodeURIComponent(a.analysis_id)}&q=${encodeURIComponent(askPrompt)}`}>
                <Bot /> {t("askAi")}
              </Link>
            </Button>
            <Button variant="outline" asChild>
              <Link href="/scan">
                <ScanLine /> {t("newScan")}
              </Link>
            </Button>
          </>
        }
      />

      <div className="grid gap-4 lg:grid-cols-5">
        <div className="space-y-4 lg:col-span-2">
          <AnalysisImage url={imageUrl} regions={a.affected_regions} />
          {a.tree_id && (
            <Button variant="soft" className="w-full" asChild>
              <Link href={`/trees/${encodeURIComponent(a.tree_id)}`}>
                <TreeDeciduous /> {t("viewTree", { code: a.tree_code ?? a.tree_id })}
              </Link>
            </Button>
          )}
        </div>

        <div className="space-y-4 lg:col-span-3">
          <Card>
            <CardContent className="space-y-5 pt-5">
              <div>
                <p className="text-xs font-medium uppercase tracking-wide text-muted-foreground">{t("disease")}</p>
                <h2 className="text-2xl font-bold text-primary">{diseaseName}</h2>
                <p className="text-sm italic text-muted-foreground">{a.scientific_name}</p>
              </div>

              {a.uncertainty_warning && (
                <p className="flex gap-2 rounded-md bg-warning-soft p-3 text-sm text-[#7a520a]">
                  <AlertTriangle className="mt-0.5 size-4 shrink-0" aria-hidden /> {a.uncertainty_warning}
                </p>
              )}

              <div className="grid gap-4 sm:grid-cols-2">
                <div className="space-y-2">
                  <div className="flex items-baseline justify-between">
                    <span className="text-sm font-medium">{t("confidence")}</span>
                    <span className="text-lg font-semibold tabular-nums">{fmt.percent(a.confidence_percent)}</span>
                  </div>
                  <div className="h-2 overflow-hidden rounded-full bg-muted" aria-hidden>
                    <div className="h-full rounded-full" style={{ width: `${a.confidence_percent}%`, background: confidenceColor }} />
                  </div>
                  <p className="text-xs text-muted-foreground">{t("confidenceExplain")}</p>
                </div>
                <div className="space-y-2">
                  <span className="text-sm font-medium">{t("severity")}</span>
                  <p className="text-lg font-semibold">{severity(a.estimated_severity)}</p>
                </div>
              </div>

              {a.confidence_note && <p className="text-xs text-muted-foreground">{a.confidence_note}</p>}
            </CardContent>
          </Card>

          <ScanExplanation analysisId={a.analysis_id} />

          <Card>
            <CardHeader>
              <CardTitle className="text-sm">{t("description")}</CardTitle>
            </CardHeader>
            <CardContent className="text-sm leading-relaxed">{a.description}</CardContent>
          </Card>

          <InfoList
            title={t("recommendations")}
            items={a.preventive_actions}
            icon={<ClipboardCheck className="size-4 text-secondary" />}
          />
          <div className="grid gap-4 md:grid-cols-2">
            <InfoList title={t("symptoms")} items={a.symptoms} />
            <InfoList title={t("causes")} items={a.possible_causes} />
          </div>
          <InfoList title={t("environment")} items={a.environmental_factors} />

          {a.top_predictions.length > 1 && (
            <Card>
              <CardHeader>
                <CardTitle className="text-sm">{t("topPredictions")}</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                {a.top_predictions.map((p) => (
                  <div key={p.rank} className="space-y-1">
                    <div className="flex justify-between text-sm">
                      <span>{p.class_label}</span>
                      <span className="tabular-nums text-muted-foreground">{fmt.percent(p.probability_percent)}</span>
                    </div>
                    <div className="h-1.5 overflow-hidden rounded-full bg-muted" aria-hidden>
                      <div className="h-full rounded-full bg-secondary" style={{ width: `${p.probability_percent}%` }} />
                    </div>
                  </div>
                ))}
              </CardContent>
            </Card>
          )}

          <p className="text-xs text-muted-foreground">
            {t("model", { version: a.model_version, mode: a.inference_mode })}
          </p>
        </div>
      </div>
    </>
  );
}
