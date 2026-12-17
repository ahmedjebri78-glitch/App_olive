"use client";

import { useQuery } from "@tanstack/react-query";
import { QueryView } from "@/components/common/query-view";
import { CardSkeleton, TilesSkeleton } from "@/components/common/skeletons";
import { farmsApi } from "@/lib/api/endpoints";
import { qk } from "@/lib/api/query-keys";
import { useAuth } from "@/providers/auth-provider";
import { useFarm } from "@/providers/farm-provider";
import { ActivityCard } from "./activity-card";
import { AlertsCard } from "./alerts-card";
import { HeroBanner } from "./hero-banner";
import { QuickActions } from "./quick-actions";
import { RiskCard } from "./risk-card";
import { NodesCard } from "./nodes-card";
import { TreeHealthCard } from "./tree-health-card";
import { WeatherCard } from "./weather-card";

export function DashboardView() {
  const { user } = useAuth();
  const { farmId } = useFarm();
  const query = useQuery({ queryKey: qk.dashboard(farmId), queryFn: () => farmsApi.dashboard(farmId) });

  return (
    <>
      <HeroBanner name={user?.full_name.split(" ")[0]} data={query.data} />
      <QueryView
        query={query}
        skeleton={
          <div className="space-y-4">
            <div className="grid gap-4 md:grid-cols-2">
              <CardSkeleton lines={4} />
              <CardSkeleton lines={4} />
            </div>
            <TilesSkeleton />
          </div>
        }
      >
        {(data) => (
          <div className="space-y-4">
            <div className="grid gap-4 md:grid-cols-2">
              <TreeHealthCard farm={data.farm} />
              <RiskCard risk={data.risk_overview} />
            </div>
            <WeatherCard />
            <NodesCard />
            <QuickActions />
            <div className="grid gap-4 lg:grid-cols-2">
              <AlertsCard alerts={data.recent_alerts} unread={data.unread_alerts_count} />
              <ActivityCard records={data.recent_activity} />
            </div>
          </div>
        )}
      </QueryView>
    </>
  );
}
