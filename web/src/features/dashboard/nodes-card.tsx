"use client";

import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { Cpu } from "lucide-react";
import { useTranslations } from "next-intl";
import { DemoBadge } from "@/components/common/demo-badge";
import { QueryView } from "@/components/common/query-view";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { nodesApi } from "@/lib/api/endpoints";
import { qk } from "@/lib/api/query-keys";
import type { NodeStatus } from "@/lib/api/types";
import { useFarm } from "@/providers/farm-provider";
import { NodeStatusBadge, nodeStatusColor, nodeStatusIcon, useProblemText } from "@/features/nodes/node-status";

const shown: NodeStatus[] = ["critical", "warning", "ok", "offline"];

/** Soil PCB nodes at a glance: how many need attention, and the worst problems first. */
export function NodesCard() {
  const t = useTranslations("nodes");
  const ts = useTranslations("nodes.status");
  const { farmId } = useFarm();
  const problemText = useProblemText();
  const query = useQuery({ queryKey: qk.nodes(farmId), queryFn: () => nodesApi.list(farmId) });

  return (
    <Card>
      <CardHeader className="flex-row items-start justify-between space-y-0">
        <div className="space-y-1">
          <CardTitle className="flex items-center gap-2">
            <Cpu className="size-5 text-secondary" aria-hidden /> {t("cardTitle")}
          </CardTitle>
          <CardDescription>{t("cardText")}</CardDescription>
        </div>
        <div className="flex items-center gap-2">
          <DemoBadge show={!!query.data?.is_simulated} />
          <Button variant="link" size="sm" className="h-auto p-0" asChild>
            <Link href="/nodes">{t("open")}</Link>
          </Button>
        </div>
      </CardHeader>
      <CardContent>
        <QueryView query={query} skeleton={<Skeleton className="h-28" />}>
          {(ov) =>
            ov.nodes.length === 0 ? (
              <div className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-dashed border-border p-4">
                <p className="text-sm text-muted-foreground">{t("emptyHint")}</p>
                <Button size="sm" asChild>
                  <Link href="/nodes">{t("add")}</Link>
                </Button>
              </div>
            ) : (
              <div className="grid gap-4 md:grid-cols-[auto_1fr]">
                <div className="grid grid-cols-4 gap-2 md:grid-cols-2">
                  {shown.map((s) => {
                    const Icon = nodeStatusIcon[s];
                    const n = (ov.counts[s] ?? 0) + (s === "offline" ? ov.counts.unknown ?? 0 : 0);
                    return (
                      <div key={s} className="flex items-center gap-2 rounded-lg border border-border/70 p-2.5">
                        <span className="grid size-7 place-items-center rounded-md text-white" style={{ background: nodeStatusColor[s] }}>
                          <Icon className="size-4" aria-hidden />
                        </span>
                        <span>
                          <span className="block text-lg font-semibold leading-none tabular-nums">{n}</span>
                          <span className="text-[11px] text-muted-foreground">{ts(s)}</span>
                        </span>
                      </div>
                    );
                  })}
                </div>
                <ul className="space-y-2">
                  {ov.nodes
                    .filter((n) => n.problems.length)
                    .sort((a, b) => (a.status === "critical" ? -1 : 0) - (b.status === "critical" ? -1 : 0))
                    .slice(0, 3)
                    .map((n) => (
                      <li key={n.id} className="flex items-start justify-between gap-3 rounded-lg bg-muted/50 p-3">
                        <div className="min-w-0">
                          <p className="text-sm font-medium">
                            {n.node_code} · {n.trees.map((tr) => tr.tree_code).join(", ")}
                          </p>
                          <p className="line-clamp-2 text-xs text-muted-foreground">{problemText(n.problems[0])}</p>
                        </div>
                        <NodeStatusBadge status={n.status} />
                      </li>
                    ))}
                  {ov.nodes.every((n) => !n.problems.length) && (
                    <li className="rounded-lg bg-leaf p-3 text-sm text-primary">{t("allGood")}</li>
                  )}
                </ul>
              </div>
            )
          }
        </QueryView>
      </CardContent>
    </Card>
  );
}
