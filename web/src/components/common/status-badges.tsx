"use client";

import { useTranslations } from "next-intl";
import { Badge, type BadgeProps } from "@/components/ui/badge";
import type { AlertSeverity, HealthStatus, RiskLevel } from "@/lib/api/types";
import { toKey } from "@/lib/utils";

type Variant = NonNullable<BadgeProps["variant"]>;

/** Translates a backend enum value, falling back to the raw value when unknown. */
export function useEnumLabel(namespace: string) {
  const t = useTranslations(`enums.${namespace}`);
  return (value: string | null | undefined) => {
    const key = toKey(value);
    return key && t.has(key) ? t(key) : (value ?? "");
  };
}

export const healthColor: Record<HealthStatus, string> = {
  Healthy: "#6D984B",
  "Needs Inspection": "#E5A52B",
  "Suspected Disease": "#D9534F",
};

const healthVariant: Record<HealthStatus, Variant> = {
  Healthy: "success",
  "Needs Inspection": "warning",
  "Suspected Disease": "critical",
};

export function HealthBadge({ status }: { status: HealthStatus }) {
  const label = useEnumLabel("health");
  return <Badge variant={healthVariant[status] ?? "muted"}>{label(status)}</Badge>;
}

export const riskVariant: Record<RiskLevel, Variant> = {
  Low: "success",
  Moderate: "warning",
  High: "critical",
  "Very High": "critical",
};

export const riskColor: Record<RiskLevel, string> = {
  Low: "#6D984B",
  Moderate: "#E5A52B",
  High: "#D9534F",
  "Very High": "#B03A36",
};

export function RiskBadge({ level }: { level: RiskLevel }) {
  const label = useEnumLabel("risk");
  return <Badge variant={riskVariant[level] ?? "muted"}>{label(level)}</Badge>;
}

const alertVariant: Record<AlertSeverity, Variant> = {
  Info: "secondary",
  Warning: "warning",
  High: "critical",
  Critical: "critical",
};

export function AlertSeverityBadge({ severity }: { severity: AlertSeverity }) {
  const label = useEnumLabel("alertSeverity");
  return <Badge variant={alertVariant[severity] ?? "muted"}>{label(severity)}</Badge>;
}

/** Severity of a disease — never derived from confidence. */
export function useSeverityLabel() {
  const t = useTranslations("common");
  return (severity: string | null | undefined) => {
    if (!severity || toKey(severity) === "not_estimated") return t("notEstimated");
    return severity;
  };
}
