"use client";

import { useQuery } from "@tanstack/react-query";
import { alertsApi } from "@/lib/api/endpoints";
import { qk } from "@/lib/api/query-keys";
import { useFarm } from "@/providers/farm-provider";

/** Small counter of unread alerts, shared by the sidebar and the mobile top bar. */
export function UnreadDot() {
  const { farmId } = useFarm();
  const { data } = useQuery({ queryKey: qk.alerts(farmId), queryFn: () => alertsApi.list(farmId) });
  const unread = data?.filter((a) => !a.is_read).length ?? 0;
  if (!unread) return null;
  return (
    <span className="min-w-5 rounded-full bg-critical px-1.5 text-center text-[11px] font-semibold leading-5 text-critical-foreground">
      {unread > 99 ? "99+" : unread}
    </span>
  );
}
