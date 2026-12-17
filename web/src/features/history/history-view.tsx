"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { History } from "lucide-react";
import { useTranslations } from "next-intl";
import { EmptyState } from "@/components/common/empty-state";
import { PageHeader } from "@/components/common/page-header";
import { QueryView } from "@/components/common/query-view";
import { ListSkeleton } from "@/components/common/skeletons";
import { useEnumLabel } from "@/components/common/status-badges";
import { Button } from "@/components/ui/button";
import { historyApi } from "@/lib/api/endpoints";
import { qk } from "@/lib/api/query-keys";
import type { HistoryRecordType } from "@/lib/api/types";
import { useFarm } from "@/providers/farm-provider";
import { HistoryItem } from "./history-item";

const types: HistoryRecordType[] = ["leaf_scan", "risk_prediction", "sensor_alert", "tree_observation"];

export function HistoryView() {
  const t = useTranslations("history");
  const typeLabel = useEnumLabel("recordType");
  const { farmId } = useFarm();
  const [type, setType] = useState<HistoryRecordType | undefined>();
  const query = useQuery({ queryKey: qk.history(farmId, type), queryFn: () => historyApi.list(farmId, type) });

  return (
    <>
      <PageHeader title={t("title")} description={t("subtitle")} />
      <div className="-mx-4 mb-4 flex gap-2 overflow-x-auto px-4 pb-1" role="tablist">
        {[undefined, ...types].map((value) => (
          <Button
            key={value ?? "all"}
            role="tab"
            aria-selected={type === value}
            size="sm"
            variant={type === value ? "default" : "outline"}
            className="shrink-0 rounded-full"
            onClick={() => setType(value)}
          >
            {value ? typeLabel(value) : t("all")}
          </Button>
        ))}
      </div>
      <QueryView query={query} skeleton={<ListSkeleton rows={6} />}>
        {(records) =>
          records.length === 0 ? (
            <EmptyState icon={History} title={t("empty")} />
          ) : (
            <ul className="space-y-2">
              {records.map((r) => (
                <li key={r.record_id}>
                  <HistoryItem record={r} />
                </li>
              ))}
            </ul>
          )
        }
      </QueryView>
    </>
  );
}
