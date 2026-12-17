"use client";

import { AlertTriangle, CheckCircle2, CircleHelp, OctagonAlert, WifiOff, type LucideIcon } from "lucide-react";
import { useTranslations } from "next-intl";
import { Badge } from "@/components/ui/badge";
import type { NodeProblem, NodeStatus } from "@/lib/api/types";

export const nodeStatusColor: Record<NodeStatus, string> = {
  ok: "#3F8F4E",
  warning: "#E5A52B",
  critical: "#D9534F",
  offline: "#7B8580",
  unknown: "#7B8580",
};

const variant = {
  ok: "success",
  warning: "warning",
  critical: "critical",
  offline: "muted",
  unknown: "muted",
} as const;

export const nodeStatusIcon: Record<NodeStatus, LucideIcon> = {
  ok: CheckCircle2,
  warning: AlertTriangle,
  critical: OctagonAlert,
  offline: WifiOff,
  unknown: CircleHelp,
};

/** Status is never shown by colour alone: icon + label. */
export function NodeStatusBadge({ status }: { status: NodeStatus }) {
  const t = useTranslations("nodes.status");
  const Icon = nodeStatusIcon[status];
  return (
    <Badge variant={variant[status]}>
      <Icon aria-hidden /> {t(status)}
    </Badge>
  );
}

/** Translated problem text; falls back to the server's English message for unknown codes. */
export function useProblemText() {
  const t = useTranslations("nodes.problems");
  return (p: NodeProblem) => {
    const key = p.code as Parameters<typeof t>[0];
    return t.has(key) ? t(key, { value: Math.round(p.value ?? 0) }) : p.message;
  };
}
