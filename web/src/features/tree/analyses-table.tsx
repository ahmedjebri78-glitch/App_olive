"use client";

import { useQuery } from "@tanstack/react-query";
import { useTranslations } from "next-intl";
import { DemoBadge } from "@/components/common/demo-badge";
import { QueryView } from "@/components/common/query-view";
import { ListSkeleton } from "@/components/common/skeletons";
import { useSeverityLabel } from "@/components/common/status-badges";
import { useFormat } from "@/components/common/use-format";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { treesApi } from "@/lib/api/endpoints";
import { qk } from "@/lib/api/query-keys";

export function AnalysesTable({ treeId }: { treeId: string }) {
  const t = useTranslations("tree");
  const tr = useTranslations("result");
  const ts = useTranslations("scan");
  const severity = useSeverityLabel();
  const fmt = useFormat();
  const query = useQuery({ queryKey: qk.treeHistory(treeId), queryFn: () => treesApi.history(treeId) });

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-sm">{t("analyses")}</CardTitle>
      </CardHeader>
      <CardContent>
        <QueryView query={query} skeleton={<ListSkeleton rows={2} />} compactError>
          {(rows) =>
            rows.length === 0 ? (
              <p className="text-sm text-muted-foreground">{t("noAnalyses")}</p>
            ) : (
              <div className="-mx-5 overflow-x-auto px-5">
                <table className="w-full min-w-[520px] text-sm">
                  <thead>
                    <tr className="border-b border-border text-start text-xs text-muted-foreground">
                      <th className="py-2 text-start font-medium">{t("date")}</th>
                      <th className="py-2 text-start font-medium">{tr("disease")}</th>
                      <th className="py-2 text-start font-medium">{tr("confidence")}</th>
                      <th className="py-2 text-start font-medium">{tr("severity")}</th>
                      <th className="py-2 text-start font-medium">{t("part")}</th>
                    </tr>
                  </thead>
                  <tbody>
                    {rows.map((a) => (
                      <tr key={a.analysis_id} className="border-b border-border/60 last:border-0">
                        <td className="py-2.5 pe-3 text-muted-foreground">{fmt.dateTime(a.created_at)}</td>
                        <td className="py-2.5 pe-3 font-medium">
                          <span className="flex flex-wrap items-center gap-1.5">
                            {a.predicted_class} <DemoBadge show={a.is_demo_mode} />
                          </span>
                        </td>
                        <td className="py-2.5 pe-3 tabular-nums">{fmt.percent(a.confidence_percent)}</td>
                        <td className="py-2.5 pe-3">{severity(a.estimated_severity)}</td>
                        <td className="py-2.5">{ts.has(`parts.${a.plant_part}`) ? ts(`parts.${a.plant_part}`) : a.plant_part}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )
          }
        </QueryView>
      </CardContent>
    </Card>
  );
}
