"use client";

import Link from "next/link";
import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { CloudRain, CloudSun, Droplets, FlaskConical, Loader2, Thermometer } from "lucide-react";
import { useTranslations } from "next-intl";
import { toast } from "sonner";
import { DemoBadge } from "@/components/common/demo-badge";
import { useErrorMessage } from "@/components/common/error-state";
import { PageHeader } from "@/components/common/page-header";
import { QueryView } from "@/components/common/query-view";
import { RiskBadge } from "@/components/common/status-badges";
import { StatTile } from "@/components/common/stat-tile";
import { useFormat } from "@/components/common/use-format";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { farmsApi, nodesApi } from "@/lib/api/endpoints";
import { qk } from "@/lib/api/query-keys";
import type { NodesOverview, NodeStatus } from "@/lib/api/types";
import { useFarm } from "@/providers/farm-provider";
import { FarmZoneCard } from "@/features/farm/farm-zone-card";
import { HardwareCard } from "./hardware-card";
import { NodeList } from "./node-list";
import { NodesMapCard } from "./nodes-map-card";
import { nodeStatusColor, nodeStatusIcon } from "./node-status";

export function NodesView() {
  const t = useTranslations("nodes");
  const { farmId } = useFarm();
  const errorMessage = useErrorMessage();
  const qc = useQueryClient();
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [placing, setPlacing] = useState(false);
  const [tab, setTab] = useState("nodes");

  const nodes = useQuery({ queryKey: qk.nodes(farmId), queryFn: () => nodesApi.list(farmId), refetchInterval: 60_000 });
  const map = useQuery({ queryKey: qk.farmMap(farmId), queryFn: () => farmsApi.map(farmId) });

  const simulate = useMutation({
    mutationFn: () => nodesApi.simulate(farmId),
    onSuccess: (data) => {
      qc.setQueryData(qk.nodes(farmId), data);
      qc.invalidateQueries({ queryKey: ["node-history"] });
      qc.invalidateQueries({ queryKey: qk.alerts(farmId) });
      toast.success(t("simulated"));
    },
    onError: (e) => toast.error(errorMessage(e)),
  });

  const select = (id: string | null) => {
    setSelectedId(id);
    if (id) setTab("nodes");
  };

  return (
    <>
      <PageHeader
        title={t("title")}
        description={t("subtitle")}
        badges={<DemoBadge show={!!nodes.data?.is_simulated} />}
        actions={
          <Button variant="outline" onClick={() => simulate.mutate()} disabled={simulate.isPending || !nodes.data?.nodes.length}>
            {simulate.isPending ? <Loader2 className="animate-spin" /> : <FlaskConical />} {t("simulate")}
          </Button>
        }
      />
      <QueryView query={nodes} skeleton={<Skeleton className="h-[640px] rounded-2xl" />}>
        {(overview) => (
          <div className="space-y-4">
            <div className="grid gap-4 xl:grid-cols-[1.3fr_1fr]">
              <WeatherStrip overview={overview} />
              <StatusCounts overview={overview} />
            </div>

            <Tabs value={tab} onValueChange={setTab}>
              <TabsList>
                <TabsTrigger value="nodes">{t("tabNodes")}</TabsTrigger>
                <TabsTrigger value="zone">{t("tabZone")}</TabsTrigger>
              </TabsList>
              <TabsContent value="nodes" className="space-y-4">
                <QueryView query={map} skeleton={<Skeleton className="h-[600px] rounded-2xl" />}>
                  {(m) => (
                    <NodesMapCard
                      map={m}
                      nodes={overview.nodes}
                      selectedId={selectedId}
                      onSelect={select}
                      placing={placing}
                      onPlacingChange={setPlacing}
                    />
                  )}
                </QueryView>
                <NodeList
                  nodes={overview.nodes}
                  selectedId={selectedId}
                  onSelect={(id) => {
                    select(id);
                    window.scrollTo({ top: 0, behavior: "smooth" });
                  }}
                />
                <HardwareCard />
              </TabsContent>
              <TabsContent value="zone">
                <QueryView query={map} skeleton={<Skeleton className="h-[600px] rounded-2xl" />}>
                  {(m) => <FarmZoneCard key={m.farm.farm_id} data={m} nodes={overview.nodes} />}
                </QueryView>
              </TabsContent>
            </Tabs>
          </div>
        )}
      </QueryView>
    </>
  );
}

function WeatherStrip({ overview }: { overview: NodesOverview }) {
  const t = useTranslations("nodes");
  const fmt = useFormat();
  const w = overview.weather;
  return (
    <Card>
      <CardHeader className="flex-row items-center justify-between space-y-0 pb-3">
        <CardTitle className="flex items-center gap-2 text-base">
          <CloudSun className="size-5 text-secondary" aria-hidden /> {t("weatherTitle")}
        </CardTitle>
        <Button variant="link" size="sm" className="h-auto p-0" asChild>
          <Link href="/weather">{t("weatherMore")}</Link>
        </Button>
      </CardHeader>
      <CardContent>
        {w ? (
          <>
            <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
              <StatTile icon={Thermometer} label={t("airTemp")} value={fmt.number(w.temperature_c)} unit="°C" hint={t("max24", { v: fmt.number(w.max_temp_next_24h_c, 0) })} />
              <StatTile icon={Droplets} label={t("humidity")} value={fmt.number(w.humidity_pct, 0)} unit="%" />
              <StatTile icon={CloudRain} label={t("rain24")} value={fmt.number(w.rain_next_24h_mm)} unit="mm" />
              <div className="rounded-lg border border-border/70 bg-card p-4">
                <p className="text-xs font-medium text-muted-foreground">{t("diseaseRisk")}</p>
                <div className="mt-2">
                  <RiskBadge level={w.risk_level} />
                </div>
                <p className="mt-1 truncate text-xs capitalize text-muted-foreground">{w.description}</p>
              </div>
            </div>
            <p className="mt-3 text-xs text-muted-foreground">{t("weatherSource")}</p>
          </>
        ) : (
          <p className="rounded-lg bg-warning-soft p-3 text-sm text-[#7a520a]">
            {t("weatherUnavailable")} {overview.weather_error}
          </p>
        )}
      </CardContent>
    </Card>
  );
}

const order: NodeStatus[] = ["critical", "warning", "ok", "offline"];

function StatusCounts({ overview }: { overview: NodesOverview }) {
  const t = useTranslations("nodes");
  const ts = useTranslations("nodes.status");
  return (
    <Card>
      <CardHeader className="pb-3">
        <CardTitle className="text-base">{t("countsTitle", { count: overview.nodes.length })}</CardTitle>
      </CardHeader>
      <CardContent className="grid grid-cols-2 gap-3">
        {order.map((s) => {
          const Icon = nodeStatusIcon[s];
          const n = (overview.counts[s] ?? 0) + (s === "offline" ? overview.counts.unknown ?? 0 : 0);
          return (
            <div key={s} className="flex items-center gap-3 rounded-lg border border-border/70 p-3">
              <span className="grid size-9 place-items-center rounded-lg text-white" style={{ background: nodeStatusColor[s] }}>
                <Icon className="size-5" aria-hidden />
              </span>
              <div>
                <p className="text-xl font-semibold tabular-nums">{n}</p>
                <p className="text-xs text-muted-foreground">{ts(s)}</p>
              </div>
            </div>
          );
        })}
      </CardContent>
    </Card>
  );
}
