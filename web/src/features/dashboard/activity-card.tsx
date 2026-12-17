"use client";

import Link from "next/link";
import { History } from "lucide-react";
import { useTranslations } from "next-intl";
import { EmptyState } from "@/components/common/empty-state";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { HistoryRecord } from "@/lib/api/types";
import { HistoryItem } from "@/features/history/history-item";

export function ActivityCard({ records }: { records: HistoryRecord[] }) {
  const t = useTranslations("dashboard");
  const tc = useTranslations("common");
  return (
    <Card>
      <CardHeader className="flex-row items-center justify-between space-y-0">
        <CardTitle>{t("recentActivity")}</CardTitle>
        <Button variant="link" size="sm" className="h-auto p-0" asChild>
          <Link href="/history">{tc("viewAll")}</Link>
        </Button>
      </CardHeader>
      <CardContent>
        {records.length === 0 ? (
          <EmptyState icon={History} title={t("noActivity")} className="p-6" />
        ) : (
          <ul className="space-y-2">
            {records.slice(0, 4).map((r) => (
              <li key={r.record_id}>
                <HistoryItem record={r} compact />
              </li>
            ))}
          </ul>
        )}
      </CardContent>
    </Card>
  );
}
