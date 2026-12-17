"use client";

import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { BellOff, CheckCheck, Loader2 } from "lucide-react";
import { useTranslations } from "next-intl";
import { toast } from "sonner";
import { EmptyState } from "@/components/common/empty-state";
import { useErrorMessage } from "@/components/common/error-state";
import { PageHeader } from "@/components/common/page-header";
import { QueryView } from "@/components/common/query-view";
import { ListSkeleton } from "@/components/common/skeletons";
import { Button } from "@/components/ui/button";
import { Tabs, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { alertsApi } from "@/lib/api/endpoints";
import { qk } from "@/lib/api/query-keys";
import { useFarm } from "@/providers/farm-provider";
import { AlertItem } from "./alert-item";

export function NotificationsView() {
  const t = useTranslations("notifications");
  const errorMessage = useErrorMessage();
  const { farmId } = useFarm();
  const qc = useQueryClient();
  const [filter, setFilter] = useState<"all" | "unread">("all");
  const query = useQuery({ queryKey: qk.alerts(farmId), queryFn: () => alertsApi.list(farmId) });

  const refresh = () => {
    qc.invalidateQueries({ queryKey: qk.alerts(farmId) });
    qc.invalidateQueries({ queryKey: qk.dashboard(farmId) });
  };

  const markOne = useMutation({
    mutationFn: alertsApi.markRead,
    onSuccess: refresh,
    onError: (e) => toast.error(errorMessage(e)),
  });

  const unread = query.data?.filter((a) => !a.is_read) ?? [];
  const markAll = useMutation({
    mutationFn: () => Promise.all(unread.map((a) => alertsApi.markRead(a.alert_id))),
    onSuccess: () => toast.success(t("allMarked")),
    onError: (e) => toast.error(errorMessage(e)),
    onSettled: refresh,
  });

  return (
    <>
      <PageHeader
        title={t("title")}
        description={t("subtitle")}
        actions={
          <Button variant="outline" onClick={() => markAll.mutate()} disabled={!unread.length || markAll.isPending}>
            {markAll.isPending ? <Loader2 className="animate-spin" /> : <CheckCheck />} {t("markAllRead")}
          </Button>
        }
      />
      <Tabs value={filter} onValueChange={(v) => setFilter(v as "all" | "unread")} className="mb-4">
        <TabsList>
          <TabsTrigger value="all">{t("all")}</TabsTrigger>
          <TabsTrigger value="unread">
            {t("unread")} ({unread.length})
          </TabsTrigger>
        </TabsList>
      </Tabs>
      <QueryView query={query} skeleton={<ListSkeleton rows={5} />}>
        {(alerts) => {
          const list = filter === "unread" ? alerts.filter((a) => !a.is_read) : alerts;
          if (!list.length)
            return <EmptyState icon={BellOff} title={filter === "unread" ? t("emptyUnread") : t("empty")} />;
          return (
            <ul className="space-y-3">
              {list.map((a) => (
                <li key={a.alert_id}>
                  <AlertItem
                    alert={a}
                    onMarkRead={() => markOne.mutate(a.alert_id)}
                    pending={markOne.isPending && markOne.variables === a.alert_id}
                  />
                </li>
              ))}
            </ul>
          );
        }}
      </QueryView>
    </>
  );
}
