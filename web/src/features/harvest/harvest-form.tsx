"use client";

import { useEffect, useMemo, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Loader2, Save } from "lucide-react";
import { useTranslations } from "next-intl";
import { toast } from "sonner";
import { DemoBadge } from "@/components/common/demo-badge";
import { useErrorMessage } from "@/components/common/error-state";
import { useFormat } from "@/components/common/use-format";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Skeleton } from "@/components/ui/skeleton";
import { harvestApi } from "@/lib/api/endpoints";
import { qk } from "@/lib/api/query-keys";
import type { HarvestEntry, TreeSummary } from "@/lib/api/types";
import { useFarm } from "@/providers/farm-provider";

type Row = { olives: string; oil: string };

/** One line per tree: kg of olives and litres of oil. Saving again for the same tree and season corrects it. */
export function HarvestForm({ season, trees, onSaved }: { season: number; trees: TreeSummary[]; onSaved: () => void }) {
  const t = useTranslations("harvest");
  const fmt = useFormat();
  const errorMessage = useErrorMessage();
  const { farmId } = useFarm();
  const qc = useQueryClient();
  const records = useQuery({ queryKey: qk.harvest(farmId, season), queryFn: () => harvestApi.list(farmId, season) });
  const [rows, setRows] = useState<Record<string, Row>>({});
  const sorted = useMemo(() => [...trees].sort((a, b) => a.tree_code.localeCompare(b.tree_code)), [trees]);

  useEffect(() => {
    if (!records.data) return;
    const next: Record<string, Row> = {};
    for (const r of records.data) next[r.tree_id] = { olives: String(r.olives_kg), oil: String(r.oil_liters) };
    setRows(next);
  }, [records.data]);

  const entries: HarvestEntry[] = sorted
    .map((tr) => ({ tree_id: tr.id, olives_kg: Number(rows[tr.id]?.olives), oil_liters: Number(rows[tr.id]?.oil) }))
    .filter((e) => rows[e.tree_id]?.olives?.trim() && rows[e.tree_id]?.oil?.trim() && e.olives_kg >= 0 && e.oil_liters >= 0);
  const invalid = entries.some((e) => e.oil_liters > e.olives_kg);
  const totalOlives = entries.reduce((s, e) => s + e.olives_kg, 0);
  const totalOil = entries.reduce((s, e) => s + e.oil_liters, 0);

  const save = useMutation({
    mutationFn: () => harvestApi.save(farmId, season, entries),
    onSuccess: () => {
      toast.success(t("saved", { count: entries.length }));
      qc.invalidateQueries({ queryKey: qk.harvest(farmId, season) });
      qc.invalidateQueries({ queryKey: qk.harvestSeasons(farmId) });
      qc.invalidateQueries({ queryKey: ["harvest-report", farmId, season] });
      onSaved();
    },
    onError: (e) => toast.error(errorMessage(e)),
  });

  const set = (id: string, key: keyof Row, value: string) =>
    setRows((r) => ({ ...r, [id]: { olives: r[id]?.olives ?? "", oil: r[id]?.oil ?? "", [key]: value } }));

  return (
    <Card>
      <CardHeader className="flex-row flex-wrap items-start justify-between gap-3 space-y-0">
        <div className="space-y-1">
          <CardTitle className="flex items-center gap-2">
            {t("enterTitle", { season })} <DemoBadge show={!!records.data?.some((r) => r.is_simulated)} />
          </CardTitle>
          <CardDescription>{t("enterText")}</CardDescription>
        </div>
        <Button onClick={() => save.mutate()} disabled={!entries.length || invalid || save.isPending}>
          {save.isPending ? <Loader2 className="animate-spin" /> : <Save />} {t("save")}
        </Button>
      </CardHeader>
      <CardContent className="space-y-3">
        {records.isLoading ? (
          <Skeleton className="h-64" />
        ) : (
          <div className="overflow-x-auto rounded-lg border border-border">
            <table className="w-full text-sm">
              <thead className="bg-muted/60 text-xs text-muted-foreground">
                <tr>
                  <th className="px-3 py-2 text-start font-medium">{t("tree")}</th>
                  <th className="px-3 py-2 text-start font-medium">{t("olivesKg")}</th>
                  <th className="px-3 py-2 text-start font-medium">{t("oilL")}</th>
                  <th className="px-3 py-2 text-start font-medium">{t("yield")}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {sorted.map((tr) => {
                  const r = rows[tr.id];
                  const o = Number(r?.olives);
                  const l = Number(r?.oil);
                  const y = o > 0 && l >= 0 && r?.oil ? (l / o) * 100 : null;
                  const bad = o >= 0 && l > o;
                  return (
                    <tr key={tr.id}>
                      <td className="px-3 py-1.5 font-medium">{tr.tree_code}</td>
                      <td className="px-3 py-1.5">
                        <Input
                          type="number"
                          inputMode="decimal"
                          min={0}
                          step="0.1"
                          value={r?.olives ?? ""}
                          onChange={(e) => set(tr.id, "olives", e.target.value)}
                          className="h-8 w-28"
                          aria-label={`${tr.tree_code} ${t("olivesKg")}`}
                        />
                      </td>
                      <td className="px-3 py-1.5">
                        <Input
                          type="number"
                          inputMode="decimal"
                          min={0}
                          step="0.1"
                          value={r?.oil ?? ""}
                          onChange={(e) => set(tr.id, "oil", e.target.value)}
                          className={bad ? "h-8 w-28 border-critical" : "h-8 w-28"}
                          aria-label={`${tr.tree_code} ${t("oilL")}`}
                          aria-invalid={bad}
                        />
                      </td>
                      <td className="px-3 py-1.5 tabular-nums text-muted-foreground">
                        {y != null ? `${fmt.number(y, 1)} L/100 kg` : "—"}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
        {invalid && <p className="text-sm text-critical">{t("invalid")}</p>}
        <p className="text-sm text-muted-foreground">
          {t("totals", { trees: entries.length, olives: fmt.number(totalOlives, 1), oil: fmt.number(totalOil, 1) })}
        </p>
      </CardContent>
    </Card>
  );
}
