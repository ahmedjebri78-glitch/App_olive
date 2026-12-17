"use client";

import Link from "next/link";
import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { CloudSun, Droplets, Loader2, Pencil, Save, Thermometer, ThermometerSun, Trash2, TreeDeciduous, Waves, X } from "lucide-react";
import { useTranslations } from "next-intl";
import { toast } from "sonner";
import { MetricChart } from "@/components/charts/metric-chart";
import { DemoBadge } from "@/components/common/demo-badge";
import { useErrorMessage } from "@/components/common/error-state";
import { StatTile } from "@/components/common/stat-tile";
import { useFormat } from "@/components/common/use-format";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Skeleton } from "@/components/ui/skeleton";
import { nodesApi } from "@/lib/api/endpoints";
import { qk } from "@/lib/api/query-keys";
import type { PcbNode } from "@/lib/api/types";
import { NodeStatusBadge, useProblemText } from "./node-status";

export function NodeDetail({ node, onClose }: { node: PcbNode; onClose: () => void }) {
  const t = useTranslations("nodes");
  const fmt = useFormat();
  const errorMessage = useErrorMessage();
  const problemText = useProblemText();
  const qc = useQueryClient();
  const [renaming, setRenaming] = useState(false);
  const [name, setName] = useState(node.name);
  const l = node.latest;

  const history = useQuery({ queryKey: qk.nodeHistory(node.id), queryFn: () => nodesApi.history(node.id, 48) });
  const points = (history.data?.points ?? []).map((p) => ({
    label: new Date(p.recorded_at).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
    moisture: p.soil_moisture_pct,
  }));

  const refresh = () => qc.invalidateQueries({ queryKey: qk.nodes(node.farm_id) });
  const rename = useMutation({
    mutationFn: () => nodesApi.update(node.id, { name: name.trim() }),
    onSuccess: () => {
      setRenaming(false);
      refresh();
    },
    onError: (e) => toast.error(errorMessage(e)),
  });
  const remove = useMutation({
    mutationFn: () => nodesApi.remove(node.id),
    onSuccess: () => {
      toast.success(t("deleted", { code: node.node_code }));
      refresh();
      onClose();
    },
    onError: (e) => toast.error(errorMessage(e)),
  });

  const moistureTone = !l ? "default" : l.soil_moisture_pct < 20 || l.soil_moisture_pct > 85 ? "warning" : "default";

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-start justify-between gap-2">
        <div className="min-w-0 space-y-1">
          {renaming ? (
            <form
              className="flex gap-2"
              onSubmit={(e) => {
                e.preventDefault();
                if (name.trim()) rename.mutate();
              }}
            >
              <Input value={name} onChange={(e) => setName(e.target.value)} maxLength={120} className="h-8" autoFocus />
              <Button size="sm" type="submit" disabled={rename.isPending} aria-label={t("save")}>
                {rename.isPending ? <Loader2 className="animate-spin" /> : <Save />}
              </Button>
            </form>
          ) : (
            <p className="flex items-center gap-2 font-semibold">
              {node.name}
              <button type="button" className="text-muted-foreground hover:text-primary" onClick={() => setRenaming(true)} aria-label={t("rename")}>
                <Pencil className="size-3.5" />
              </button>
            </p>
          )}
          <p className="text-xs text-muted-foreground" dir="ltr">
            {node.node_code} · {node.latitude.toFixed(6)}, {node.longitude.toFixed(6)}
          </p>
        </div>
        <div className="flex items-center gap-2">
          <DemoBadge show={!!l?.is_simulated} />
          <NodeStatusBadge status={node.status} />
          <Button variant="ghost" size="icon" className="size-8" onClick={onClose} aria-label={t("close")}>
            <X />
          </Button>
        </div>
      </div>

      {node.problems.length > 0 ? (
        <ul className="space-y-2">
          {node.problems.map((p) => (
            <li
              key={p.code}
              className={
                p.severity === "critical"
                  ? "rounded-lg border border-critical/30 bg-critical-soft p-3 text-sm text-critical"
                  : "rounded-lg border border-warning/40 bg-warning-soft p-3 text-sm text-[#7a520a]"
              }
            >
              {problemText(p)}
            </li>
          ))}
        </ul>
      ) : (
        l && <p className="rounded-lg bg-leaf p-3 text-sm text-primary">{t("noProblem")}</p>
      )}

      {l ? (
        <div className="grid grid-cols-2 gap-3">
          <StatTile icon={Droplets} label={t("soilMoisture")} value={fmt.number(l.soil_moisture_pct, 0)} unit="%" tone={moistureTone} hint={t("raw", { adc: l.soil_moisture_adc })} />
          <StatTile icon={ThermometerSun} label={t("soilTemp")} value={fmt.number(l.soil_temperature_c)} unit="°C" />
          <StatTile
            icon={Waves}
            label={t("ec")}
            value={fmt.number(l.ec25_ms_cm, 2)}
            unit="dS/m"
            tone={(l.ec25_ms_cm ?? 0) >= 6 ? "critical" : (l.ec25_ms_cm ?? 0) >= 4 ? "warning" : "default"}
            hint={l.ec_adc != null ? t("ecHint", { raw: fmt.number(l.ec_ms_cm, 2), adc: l.ec_adc }) : undefined}
          />
          <StatTile
            icon={Thermometer}
            label={t("airTempLocal")}
            value={fmt.number(l.air_temperature_c)}
            unit="°C"
            tone={(l.air_temperature_c ?? 20) <= 0 || (l.air_temperature_c ?? 20) >= 38 ? "warning" : "default"}
          />
          <StatTile
            icon={CloudSun}
            label={t("airHumidityLocal")}
            value={fmt.number(l.air_humidity_pct, 0)}
            unit="%"
            tone={(l.air_humidity_pct ?? 0) >= 85 ? "warning" : "default"}
          />
        </div>
      ) : (
        <p className="rounded-lg border border-dashed border-border p-3 text-sm text-muted-foreground">{t("noReading")}</p>
      )}
      <p className="text-xs text-muted-foreground">
        {t("lastSeen")}: {node.last_seen_at ? fmt.dateTime(node.last_seen_at) : t("never")} ·{" "}
        {t("calibration", { dry: node.soil_dry_adc, wet: node.soil_wet_adc, ec: node.ec_full_scale_ms })}
      </p>

      <div>
        <p className="mb-2 flex items-center gap-1.5 text-sm font-medium">
          <TreeDeciduous className="size-4 text-secondary" aria-hidden /> {t("trees")}
        </p>
        {node.trees.length === 0 ? (
          <p className="text-sm text-muted-foreground">{t("noTrees")}</p>
        ) : (
          <div className="flex flex-wrap gap-2">
            {node.trees.map((tr) => (
              <Button key={tr.id} variant="soft" size="sm" asChild>
                <Link href={`/trees/${encodeURIComponent(tr.id)}`}>{tr.tree_code}</Link>
              </Button>
            ))}
          </div>
        )}
      </div>

      <div>
        <p className="mb-1 text-sm font-medium">{t("history")}</p>
        {history.isLoading ? (
          <Skeleton className="h-[160px]" />
        ) : points.length < 2 ? (
          <p className="text-sm text-muted-foreground">{t("noHistory")}</p>
        ) : (
          <MetricChart data={points} xKey="label" yKey="moisture" color="#315C3B" unit="%" height={160} domain={[0, 100]} formatValue={(v) => v.toFixed(0)} />
        )}
      </div>

      <div className="flex justify-between gap-2 border-t border-border pt-3">
        <p className="text-xs text-muted-foreground">{t("moveHint")}</p>
        <Button
          variant="ghost"
          size="sm"
          className="text-critical hover:bg-critical-soft hover:text-critical"
          disabled={remove.isPending}
          onClick={() => window.confirm(t("deleteConfirm", { code: node.node_code })) && remove.mutate()}
        >
          {remove.isPending ? <Loader2 className="animate-spin" /> : <Trash2 />} {t("delete")}
        </Button>
      </div>
    </div>
  );
}
