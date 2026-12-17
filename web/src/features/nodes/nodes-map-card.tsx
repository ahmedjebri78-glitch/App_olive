"use client";

import dynamic from "next/dynamic";
import { useMemo, useState } from "react";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { Cpu, Layers, LocateFixed, Move, Plus, Shrink, X } from "lucide-react";
import { useTranslations } from "next-intl";
import { toast } from "sonner";
import { useErrorMessage } from "@/components/common/error-state";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { farmZoneApi, nodesApi } from "@/lib/api/endpoints";
import { qk } from "@/lib/api/query-keys";
import type { FarmMap, PcbNode } from "@/lib/api/types";
import type { LatLng } from "@/lib/geo/polygon";
import { cn } from "@/lib/utils";
import type { BaseLayer } from "@/features/farm/zone-map";
import { NewNodeForm } from "./new-node-form";
import { NodeDetail } from "./node-detail";

const ZoneMap = dynamic(() => import("@/features/farm/zone-map"), {
  ssr: false,
  loading: () => <Skeleton className="h-full w-full rounded-none" />,
});

const noop = () => {};

function nextCode(nodes: PcbNode[]) {
  const used = new Set(nodes.map((n) => n.node_code));
  for (let i = nodes.length + 1; ; i++) {
    const code = `PCB-${String(i).padStart(2, "0")}`;
    if (!used.has(code)) return code;
  }
}

export function NodesMapCard({
  map,
  nodes,
  selectedId,
  onSelect,
  placing,
  onPlacingChange,
}: {
  map: FarmMap;
  nodes: PcbNode[];
  selectedId: string | null;
  onSelect: (id: string | null) => void;
  placing: boolean;
  onPlacingChange: (v: boolean) => void;
}) {
  const t = useTranslations("nodes");
  const errorMessage = useErrorMessage();
  const qc = useQueryClient();
  const [baseLayer, setBaseLayer] = useState<BaseLayer>("satellite");
  const [pending, setPending] = useState<LatLng | null>(null);
  const [movingId, setMovingId] = useState<string | null>(null);
  const selected = nodes.find((n) => n.id === selectedId) ?? null;
  // Fly to a node only when the selection changes (a new object every render would re-fly constantly).
  const flyTo = useMemo<{ point: LatLng; key: number } | null>(
    () => (selected ? { point: [selected.latitude, selected.longitude], key: Date.now() } : null),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [selectedId],
  );

  const move = useMutation({
    mutationFn: ({ id, p }: { id: string; p: LatLng }) => nodesApi.update(id, { latitude: p[0], longitude: p[1] }),
    onSuccess: (node) => {
      toast.success(t("moved", { code: node.node_code, count: node.trees.length }));
      qc.invalidateQueries({ queryKey: qk.nodes(map.farm.farm_id) });
    },
    onError: (e) => {
      toast.error(errorMessage(e));
      qc.invalidateQueries({ queryKey: qk.nodes(map.farm.farm_id) });
    },
  });

  const fit = useMutation({
    mutationFn: () => farmZoneApi.moveIntoZone(map.farm.farm_id),
    onSuccess: () => {
      toast.success(t("fitted"));
      qc.invalidateQueries({ queryKey: qk.nodes(map.farm.farm_id) });
      qc.invalidateQueries({ queryKey: qk.farmMap(map.farm.farm_id) });
    },
    onError: (e) => toast.error(errorMessage(e)),
  });

  const moveToGps = (id: string) => {
    if (!navigator.geolocation) return toast.error(errorMessage(new Error("GPS")));
    navigator.geolocation.getCurrentPosition(
      (pos) => move.mutate({ id, p: [pos.coords.latitude, pos.coords.longitude] }),
      (err) => toast.error(err.message),
      { enableHighAccuracy: true, timeout: 10_000 },
    );
  };

  const stopPlacing = () => {
    setPending(null);
    onPlacingChange(false);
  };

  const hint = movingId ? t("moveHintClick") : placing ? (pending ? t("placeConfirmHint") : t("placeHint")) : nodes.length ? t("viewHint") : t("emptyHint");

  return (
    <Card className="overflow-hidden">
      <div className="grid lg:grid-cols-[1.6fr_1fr]">
        <div className="relative h-[440px] border-b border-border lg:h-[600px] lg:border-b-0 lg:border-e">
          <ZoneMap
            data={map}
            points={map.farm.boundary_polygon as LatLng[]}
            mode={placing || movingId ? "place" : "view"}
            rectStart={null}
            baseLayer={baseLayer}
            me={null}
            flyTo={flyTo}
            nodes={nodes}
            selectedNodeId={selectedId}
            pendingNode={pending}
            onSelectNode={(id) => {
              if (!placing) onSelect(id);
            }}
            onMoveNode={(id, p) => move.mutate({ id, p })}
            onMapClick={(p) => {
              if (movingId) {
                move.mutate({ id: movingId, p });
                setMovingId(null);
              } else if (placing) setPending(p);
            }}
            onMovePoint={noop}
            onInsertPoint={noop}
            onRemovePoint={noop}
            onCenter={noop}
          />
          <div className="absolute end-3 top-3 z-[400] flex flex-col gap-2">
            <Button size="sm" variant="outline" className="shadow-md" onClick={() => setBaseLayer((b) => (b === "satellite" ? "plan" : "satellite"))}>
              <Layers /> {baseLayer === "satellite" ? t("plan") : t("satellite")}
            </Button>
            {map.farm.boundary_polygon.length >= 3 && !placing && (
              <Button size="sm" variant="outline" className="shadow-md" onClick={() => fit.mutate()} disabled={fit.isPending}>
                <Shrink /> {t("fitZone")}
              </Button>
            )}
            {selected && !placing && (
              <>
                <Button size="sm" variant={movingId ? "default" : "outline"} className="shadow-md" onClick={() => setMovingId(movingId ? null : selected.id)}>
                  {movingId ? <X /> : <Move />} {movingId ? t("cancelAdd") : t("moveNode")}
                </Button>
                <Button size="sm" variant="outline" className="shadow-md" onClick={() => moveToGps(selected.id)}>
                  <LocateFixed /> {t("nodeHere")}
                </Button>
              </>
            )}
            {placing ? (
              <Button size="sm" variant="outline" className="shadow-md" onClick={stopPlacing}>
                <X /> {t("cancelAdd")}
              </Button>
            ) : (
              <Button
                size="sm"
                className="shadow-md"
                onClick={() => {
                  onSelect(null);
                  onPlacingChange(true);
                }}
              >
                <Plus /> {t("add")}
              </Button>
            )}
          </div>
          <div
            className={cn(
              "pointer-events-none absolute inset-x-3 bottom-3 z-[400] mx-auto w-fit max-w-[95%] rounded-full px-4 py-2 text-center text-xs font-medium shadow-lg",
              placing ? "bg-warning text-foreground" : "bg-card/95 text-foreground",
            )}
          >
            {hint}
          </div>
        </div>

        <CardContent className="max-h-[600px] overflow-y-auto pt-5">
          {placing && pending ? (
            <NewNodeForm
              key={`${pending[0]}-${pending[1]}`}
              farmId={map.farm.farm_id}
              position={pending}
              suggestedCode={nextCode(nodes)}
              onDone={(node) => {
                stopPlacing();
                if (node) onSelect(node.id);
              }}
            />
          ) : selected ? (
            <NodeDetail key={selected.id} node={selected} onClose={() => onSelect(null)} />
          ) : (
            <div className="flex h-full min-h-[240px] flex-col items-center justify-center gap-3 text-center">
              <span className="rounded-2xl bg-leaf p-4">
                <Cpu className="size-8 text-primary" aria-hidden />
              </span>
              <p className="font-semibold">{placing ? t("placeTitle") : t("selectTitle")}</p>
              <p className="max-w-xs text-sm text-muted-foreground">{placing ? t("placeHint") : t("selectText")}</p>
            </div>
          )}
        </CardContent>
      </div>
    </Card>
  );
}
