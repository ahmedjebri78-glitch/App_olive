"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { useTranslations } from "next-intl";
import { PageHeader } from "@/components/common/page-header";
import { QueryView } from "@/components/common/query-view";
import { ListSkeleton } from "@/components/common/skeletons";
import { Label } from "@/components/ui/label";
import { NativeSelect } from "@/components/ui/native-select";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { farmsApi, harvestApi } from "@/lib/api/endpoints";
import { qk } from "@/lib/api/query-keys";
import { useFarm } from "@/providers/farm-provider";
import { HarvestForm } from "./harvest-form";
import { HarvestReportView } from "./harvest-report-view";

/** The olive season ends with the harvest in Oct–Jan: before October we are still in last year's season. */
function currentSeason() {
  const now = new Date();
  return now.getMonth() >= 9 ? now.getFullYear() : now.getFullYear() - 1;
}

export function HarvestView() {
  const t = useTranslations("harvest");
  const { farmId } = useFarm();
  const [season, setSeason] = useState(currentSeason());
  const [tab, setTab] = useState("report");
  const seasons = useQuery({ queryKey: qk.harvestSeasons(farmId), queryFn: () => harvestApi.seasons(farmId) });
  const map = useQuery({ queryKey: qk.farmMap(farmId), queryFn: () => farmsApi.map(farmId) });

  const options = Array.from(new Set([currentSeason(), currentSeason() - 1, ...(seasons.data ?? [])])).sort((a, b) => b - a);
  const hasHarvest = seasons.data?.includes(season) ?? false;

  return (
    <>
      <PageHeader
        title={t("title")}
        description={t("subtitle")}
        actions={
          <div className="flex items-center gap-2">
            <Label htmlFor="season" className="text-sm text-muted-foreground">
              {t("season")}
            </Label>
            <NativeSelect id="season" value={season} onChange={(e) => setSeason(Number(e.target.value))} className="w-28">
              {options.map((s) => (
                <option key={s} value={s}>
                  {s}
                </option>
              ))}
            </NativeSelect>
          </div>
        }
      />
      <Tabs value={tab} onValueChange={setTab}>
        <TabsList>
          <TabsTrigger value="report">{t("tabReport")}</TabsTrigger>
          <TabsTrigger value="enter">{t("tabEnter")}</TabsTrigger>
        </TabsList>
        <TabsContent value="report">
          <HarvestReportView key={season} season={season} hasHarvest={hasHarvest} onEnter={() => setTab("enter")} />
        </TabsContent>
        <TabsContent value="enter">
          <QueryView query={map} skeleton={<ListSkeleton rows={5} />}>
            {(m) => <HarvestForm key={`${farmId}-${season}`} season={season} trees={m.trees} onSaved={() => setTab("report")} />}
          </QueryView>
        </TabsContent>
      </Tabs>
    </>
  );
}
