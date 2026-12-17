"use client";

import dynamic from "next/dynamic";
import { useState } from "react";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import {
  Crosshair,
  Layers,
  MapPinPlus,
  Loader2,
  LocateFixed,
  MousePointerClick,
  PenLine,
  RectangleHorizontal,
  Save,
  Trash2,
  Undo2,
  X,
} from "lucide-react";
import { useTranslations } from "next-intl";
import { toast } from "sonner";
import { useErrorMessage } from "@/components/common/error-state";
import { useFormat } from "@/components/common/use-format";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { farmsApi } from "@/lib/api/endpoints";
import type { FarmMap, PcbNode } from "@/lib/api/types";
import {
  areaHectares,
  centroid,
  nearestEdge,
  perimeterM,
  rectangle,
  squareAround,
  type LatLng,
} from "@/lib/geo/polygon";
import { cn } from "@/lib/utils";
import type { BaseLayer, DrawMode } from "./zone-map";

const ZoneMap = dynamic(() => import("./zone-map"), {
  ssr: false,
  loading: () => <Skeleton className="h-full w-full rounded-none" />,
});

export function FarmZoneCard({ data, nodes = [] }: { data: FarmMap; nodes?: PcbNode[] }) {
  const t = useTranslations("zone");
  const errorMessage = useErrorMessage();
  const fmt = useFormat();
  const qc = useQueryClient();

  const saved = data.farm.boundary_polygon as LatLng[];
  const [points, setPoints] = useState<LatLng[]>(saved);
  const [mode, setMode] = useState<DrawMode>("view");
  const [rectStart, setRectStart] = useState<LatLng | null>(null);
  const [baseLayer, setBaseLayer] = useState<BaseLayer>("satellite");
  const [me, setMe] = useState<LatLng | null>(null);
  const [flyTo, setFlyTo] = useState<{ point: LatLng; key: number } | null>(null);
  const [locating, setLocating] = useState(false);
  const [center, setCenter] = useState<LatLng>([data.farm.latitude, data.farm.longitude]);

  const editing = mode === "edit" || mode === "rectangle";
  const hasZone = saved.length >= 3;
  const area = areaHectares(points);
  const perimeter = perimeterM(points);

  const save = useMutation({
    mutationFn: () => farmsApi.updateBoundary(data.farm.farm_id, points),
    onSuccess: (farm) => {
      toast.success(t("saved", { area: fmt.number(farm.area_hectares, 2) }));
      setMode("view");
      qc.invalidateQueries({ queryKey: ["farm-map"] });
      qc.invalidateQueries({ queryKey: ["farms"] });
      qc.invalidateQueries({ queryKey: ["dashboard"] });
      qc.invalidateQueries({ queryKey: ["weather"] });
    },
    onError: (e) => toast.error(errorMessage(e)),
  });

  const startDrawing = (next: DrawMode) => {
    setMode(next);
    setRectStart(null);
    setPoints([]);
  };

  const cancel = () => {
    setMode("view");
    setRectStart(null);
    setPoints(saved);
  };

  const insertAfter = (i: number, p: LatLng) =>
    setPoints((prev) => (prev.length >= 100 ? prev : [...prev.slice(0, i + 1), p, ...prev.slice(i + 1)]));

  const onMapClick = (p: LatLng) => {
    if (mode === "edit") {
      // < 3 points: keep adding corners in order; afterwards insert on the closest side.
      if (points.length < 3) return setPoints((prev) => [...prev, p]);
      return insertAfter(nearestEdge(points, p), p);
    }
    if (mode === "rectangle") {
      if (!rectStart) return setRectStart(p);
      setPoints(rectangle(rectStart, p));
      setRectStart(null);
    }
  };

  /** New editable square zone at my GPS position (or the map centre). */
  const zoneHere = () => {
    const at = me ?? center;
    setPoints(squareAround(at, 120));
    setRectStart(null);
    setMode("edit");
    setFlyTo({ point: at, key: Date.now() });
  };

  const locateMe = () => {
    if (!navigator.geolocation) return toast.error(t("geoUnavailable"));
    setLocating(true);
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        const p: LatLng = [pos.coords.latitude, pos.coords.longitude];
        setMe(p);
        setFlyTo({ point: p, key: Date.now() });
        setLocating(false);
      },
      () => {
        setLocating(false);
        toast.error(t("geoDenied"));
      },
      { enableHighAccuracy: true, timeout: 10_000 },
    );
  };

  const hint =
    mode === "edit"
      ? points.length < 3
        ? t("hintPoints")
        : t("hintEdit")
      : mode === "rectangle"
        ? rectStart
          ? t("hintRectSecond")
          : t("hintRectFirst")
        : hasZone
          ? t("hintView")
          : t("hintEmpty");

  return (
    <Card className="overflow-hidden">
      <CardHeader className="flex-row flex-wrap items-start justify-between gap-3 space-y-0">
        <div className="space-y-1">
          <CardTitle className="flex items-center gap-2">
            {t("title")}
            {hasZone ? <Badge variant="success">{t("geofenceOn")}</Badge> : <Badge variant="warning">{t("geofenceOff")}</Badge>}
          </CardTitle>
          <CardDescription>{t("subtitle", { farm: data.farm.name })}</CardDescription>
        </div>
        <div className="flex flex-wrap gap-2">
          {!editing ? (
            <>
              {hasZone && (
                <Button size="sm" onClick={() => setMode("edit")}>
                  <MousePointerClick /> {t("editZone")}
                </Button>
              )}
              <Button size="sm" variant={hasZone ? "secondary" : "default"} onClick={() => startDrawing("edit")}>
                <PenLine /> {t("drawPoints")}
              </Button>
              <Button size="sm" variant="outline" onClick={() => startDrawing("rectangle")}>
                <RectangleHorizontal /> {t("drawRect")}
              </Button>
            </>
          ) : (
            <>
              <Button size="sm" variant="outline" onClick={() => setPoints((p) => p.slice(0, -1))} disabled={!points.length}>
                <Undo2 /> {t("undo")}
              </Button>
              <Button size="sm" variant="outline" onClick={() => { setPoints([]); setRectStart(null); }} disabled={!points.length && !rectStart}>
                <Trash2 /> {t("clear")}
              </Button>
              <Button size="sm" variant="ghost" onClick={cancel}>
                <X /> {t("cancel")}
              </Button>
              <Button size="sm" onClick={() => save.mutate()} disabled={points.length < 3 || save.isPending}>
                {save.isPending ? <Loader2 className="animate-spin" /> : <Save />} {t("save")}
              </Button>
            </>
          )}
        </div>
      </CardHeader>

      <div className="relative h-[460px] border-y border-border lg:h-[540px]">
        <ZoneMap
          data={data}
          points={points}
          mode={mode}
          rectStart={rectStart}
          baseLayer={baseLayer}
          me={me}
          flyTo={flyTo}
          nodes={nodes}
          onMapClick={onMapClick}
          onMovePoint={(i, p) => setPoints((prev) => prev.map((q, j) => (j === i ? p : q)))}
          onInsertPoint={insertAfter}
          onRemovePoint={(i) => setPoints((prev) => prev.filter((_, j) => j !== i))}
          onCenter={setCenter}
        />
        {/* Floating map controls */}
        <div className="absolute end-3 top-3 z-[400] flex flex-col gap-2">
          <Button
            size="sm"
            variant="outline"
            className="shadow-md"
            onClick={() => setBaseLayer((b) => (b === "satellite" ? "plan" : "satellite"))}
          >
            <Layers /> {baseLayer === "satellite" ? t("plan") : t("satellite")}
          </Button>
          <Button size="sm" variant="outline" className="shadow-md" onClick={locateMe} disabled={locating}>
            {locating ? <Loader2 className="animate-spin" /> : <LocateFixed />} {t("myPosition")}
          </Button>
          <Button
            size="sm"
            variant="outline"
            className="shadow-md"
            onClick={() =>
              setFlyTo({ point: points.length >= 3 ? centroid(points) : [data.farm.latitude, data.farm.longitude], key: Date.now() })
            }
          >
            <Crosshair /> {t("myFarm")}
          </Button>
          <Button size="sm" className="shadow-md" onClick={zoneHere}>
            <MapPinPlus /> {me ? t("zoneAtMe") : t("zoneHere")}
          </Button>
        </div>
        <div
          className={cn(
            "pointer-events-none absolute inset-x-3 bottom-3 z-[400] mx-auto w-fit max-w-[95%] rounded-full px-4 py-2 text-center text-xs font-medium shadow-lg",
            editing ? "bg-warning text-foreground" : "bg-card/95 text-foreground",
          )}
        >
          {hint}
        </div>
      </div>

      <CardContent className="grid gap-4 pt-5 md:grid-cols-[1fr_1.4fr]">
        <dl className="grid grid-cols-3 gap-3">
          <Stat label={t("points")} value={String(points.length)} />
          <Stat label={t("area")} value={`${fmt.number(area, 2)} ha`} />
          <Stat label={t("perimeter")} value={perimeter >= 1000 ? `${fmt.number(perimeter / 1000, 2)} km` : `${fmt.number(perimeter, 0)} m`} />
        </dl>
        <div className="max-h-40 overflow-y-auto rounded-lg border border-border">
          {points.length === 0 ? (
            <p className="p-3 text-sm text-muted-foreground">{t("noPoints")}</p>
          ) : (
            <ol className="divide-y divide-border text-xs" dir="ltr">
              {points.map((p, i) => (
                <li key={i} className="flex items-center justify-between gap-2 px-3 py-1.5">
                  <span className="grid size-5 place-items-center rounded-full bg-warning text-[10px] font-bold">{i + 1}</span>
                  <span className="flex-1 tabular-nums text-muted-foreground">
                    {p[0].toFixed(6)}, {p[1].toFixed(6)}
                  </span>
                  {editing && (
                    <button
                      type="button"
                      className="rounded p-1 text-muted-foreground hover:bg-critical-soft hover:text-critical"
                      onClick={() => setPoints((prev) => prev.filter((_, j) => j !== i))}
                      aria-label={t("removePoint", { n: i + 1 })}
                    >
                      <Trash2 className="size-3.5" />
                    </button>
                  )}
                </li>
              ))}
            </ol>
          )}
        </div>
      </CardContent>
    </Card>
  );
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-lg bg-leaf/60 p-3">
      <dt className="text-xs text-muted-foreground">{label}</dt>
      <dd className="text-lg font-semibold tabular-nums text-primary">{value}</dd>
    </div>
  );
}
