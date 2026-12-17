"use client";

import Link from "next/link";
import { AlertTriangle, Eye, Leaf, Plane, ShieldAlert, type LucideIcon } from "lucide-react";
import { useTranslations } from "next-intl";
import { DemoBadge } from "@/components/common/demo-badge";
import { useEnumLabel, useSeverityLabel } from "@/components/common/status-badges";
import { useFormat } from "@/components/common/use-format";
import { Badge } from "@/components/ui/badge";
import type { HistoryRecord, HistoryRecordType } from "@/lib/api/types";
import { cn } from "@/lib/utils";

const icons: Record<HistoryRecordType, LucideIcon> = {
  leaf_scan: Leaf,
  drone_analysis: Plane,
  risk_prediction: ShieldAlert,
  sensor_alert: AlertTriangle,
  tree_observation: Eye,
};

export function HistoryItem({ record, compact }: { record: HistoryRecord; compact?: boolean }) {
  const t = useTranslations("history");
  const type = useEnumLabel("recordType");
  const severity = useSeverityLabel();
  const fmt = useFormat();
  const Icon = icons[record.record_type] ?? Leaf;
  const isDiagnosis = record.record_type === "leaf_scan" || record.record_type === "drone_analysis";

  const body = (
    <div className={cn("flex items-start gap-3 rounded-lg border border-border/70 bg-card p-3", record.tree_id && "transition-colors hover:bg-leaf/40")}>
      <span className="grid size-9 shrink-0 place-items-center rounded-md bg-leaf text-primary">
        <Icon className="size-4" aria-hidden />
      </span>
      <div className="min-w-0 flex-1 space-y-1">
        <div className="flex flex-wrap items-center gap-2">
          <p className="truncate text-sm font-medium">{record.title}</p>
          {!compact && <Badge variant="muted">{type(record.record_type)}</Badge>}
          {record.status_badge && <Badge variant="outline">{record.status_badge}</Badge>}
          {!compact && <DemoBadge show={record.is_simulated} />}
        </div>
        {record.subtitle && <p className="line-clamp-2 text-xs text-muted-foreground">{record.subtitle}</p>}
        <div className="flex flex-wrap gap-x-3 gap-y-1 text-xs text-muted-foreground">
          <span>{fmt.dateTime(record.created_at)}</span>
          {record.tree_code && <span>{t("tree", { code: record.tree_code })}</span>}
          {record.confidence_percent != null && (
            <span>{t("confidence", { value: fmt.percent(record.confidence_percent) })}</span>
          )}
          {isDiagnosis && <span>{t("severity", { value: severity(record.estimated_severity) })}</span>}
        </div>
      </div>
    </div>
  );

  return record.tree_id ? (
    <Link href={`/trees/${encodeURIComponent(record.tree_id)}`} className="block">
      {body}
    </Link>
  ) : (
    body
  );
}
