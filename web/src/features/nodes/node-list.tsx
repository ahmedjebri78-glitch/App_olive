"use client";

import { CloudSun, Droplets, ThermometerSun, Waves } from "lucide-react";
import { useTranslations } from "next-intl";
import { useFormat } from "@/components/common/use-format";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { NodeStatus, PcbNode } from "@/lib/api/types";
import { cn } from "@/lib/utils";
import { NodeStatusBadge, nodeStatusColor, useProblemText } from "./node-status";

const rank: Record<NodeStatus, number> = { critical: 0, warning: 1, offline: 2, unknown: 3, ok: 4 };

/** Nodes sorted worst first, so problems are seen before healthy nodes. */
export function NodeList({
  nodes,
  selectedId,
  onSelect,
}: {
  nodes: PcbNode[];
  selectedId: string | null;
  onSelect: (id: string) => void;
}) {
  const t = useTranslations("nodes");
  const fmt = useFormat();
  const problemText = useProblemText();
  if (!nodes.length) return null;
  const sorted = [...nodes].sort((a, b) => rank[a.status] - rank[b.status] || a.node_code.localeCompare(b.node_code));

  return (
    <Card>
      <CardHeader className="pb-3">
        <CardTitle className="text-base">{t("listTitle")}</CardTitle>
      </CardHeader>
      <CardContent className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
        {sorted.map((n) => (
          <button
            key={n.id}
            type="button"
            onClick={() => onSelect(n.id)}
            className={cn(
              "card-hover rounded-xl border bg-card p-4 text-start",
              n.id === selectedId ? "border-primary ring-2 ring-primary/30" : "border-border/70",
            )}
            style={{ borderInlineStartWidth: 4, borderInlineStartColor: nodeStatusColor[n.status] }}
          >
            <div className="flex items-start justify-between gap-2">
              <div className="min-w-0">
                <p className="truncate font-semibold">{n.name}</p>
                <p className="text-xs text-muted-foreground" dir="ltr">
                  {n.node_code} · {n.trees.map((tr) => tr.tree_code).join(", ") || t("noTrees")}
                </p>
              </div>
              <NodeStatusBadge status={n.status} />
            </div>
            {n.latest ? (
              <div className="mt-3 flex flex-wrap gap-x-4 gap-y-1 text-sm tabular-nums">
                <span className="flex items-center gap-1">
                  <Droplets className="size-4 text-secondary" aria-hidden /> {fmt.number(n.latest.soil_moisture_pct, 0)} %
                </span>
                {n.latest.soil_temperature_c != null && (
                  <span className="flex items-center gap-1">
                    <ThermometerSun className="size-4 text-secondary" aria-hidden /> {fmt.number(n.latest.soil_temperature_c)} °C
                  </span>
                )}
                {n.latest.ec25_ms_cm != null && (
                  <span className="flex items-center gap-1">
                    <Waves className="size-4 text-secondary" aria-hidden /> {fmt.number(n.latest.ec25_ms_cm, 1)} dS/m
                  </span>
                )}
                {n.latest.air_humidity_pct != null && (
                  <span className="flex items-center gap-1">
                    <CloudSun className="size-4 text-secondary" aria-hidden /> {fmt.number(n.latest.air_humidity_pct, 0)} %
                  </span>
                )}
              </div>
            ) : (
              <p className="mt-3 text-sm text-muted-foreground">{t("noReading")}</p>
            )}
            {n.problems[0] && <p className="mt-2 line-clamp-2 text-xs text-muted-foreground">{problemText(n.problems[0])}</p>}
          </button>
        ))}
      </CardContent>
    </Card>
  );
}
