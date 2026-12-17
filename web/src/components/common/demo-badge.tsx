"use client";

import { FlaskConical } from "lucide-react";
import { useTranslations } from "next-intl";
import { Badge } from "@/components/ui/badge";

/** Shown whenever the backend flags the data as simulated / demo mode. */
export function DemoBadge({ show = true, className }: { show?: boolean; className?: string }) {
  const t = useTranslations("common");
  if (!show) return null;
  return (
    <Badge variant="demo" className={className} title={t("demoDataHint")}>
      <FlaskConical aria-hidden /> {t("demoData")}
    </Badge>
  );
}
