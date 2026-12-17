"use client";

import { useQuery, useQueryClient } from "@tanstack/react-query";
import { CheckCircle2, Languages, Loader2, Server, Sprout, XCircle } from "lucide-react";
import { useTranslations } from "next-intl";
import { toast } from "sonner";
import { ErrorState } from "@/components/common/error-state";
import { LanguageSwitcher } from "@/components/common/language-switcher";
import { PageHeader } from "@/components/common/page-header";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { NativeSelect } from "@/components/ui/native-select";
import { Skeleton } from "@/components/ui/skeleton";
import { apiBase } from "@/lib/api/config";
import { authApi, healthCheck } from "@/lib/api/endpoints";
import { qk } from "@/lib/api/query-keys";
import type { Locale } from "@/i18n/config";
import { useFarm } from "@/providers/farm-provider";

export function SettingsView() {
  const t = useTranslations("settings");
  const qc = useQueryClient();

  const onLanguage = (locale: Locale) => {
    toast.success(t("languageChanged"));
    // Keep the account preference in sync; the UI switch itself never depends on this call.
    authApi
      .updateProfile({ preferred_language: locale })
      .then((u) => qc.setQueryData(qk.me, u))
      .catch(() => undefined);
  };

  return (
    <>
      <PageHeader title={t("title")} description={t("subtitle")} />
      <div className="grid gap-4 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Languages className="size-5 text-secondary" /> {t("language")}
            </CardTitle>
            <CardDescription>{t("languageHint")}</CardDescription>
          </CardHeader>
          <CardContent>
            <LanguageSwitcher size="lg" onChange={onLanguage} />
          </CardContent>
        </Card>
        <FarmCard />
        <ServerCard />
      </div>
    </>
  );
}

function FarmCard() {
  const t = useTranslations("settings");
  const { farmId, setFarmId, farmsQuery } = useFarm();

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Sprout className="size-5 text-secondary" /> {t("farm")}
        </CardTitle>
        <CardDescription>{t("farmHint")}</CardDescription>
      </CardHeader>
      <CardContent>
        {farmsQuery.isPending ? (
          <Skeleton className="h-10" />
        ) : farmsQuery.isError ? (
          <ErrorState error={farmsQuery.error} onRetry={() => farmsQuery.refetch()} compact />
        ) : (
          <NativeSelect value={farmId} onChange={(e) => setFarmId(e.target.value)} aria-label={t("farm")}>
            {farmsQuery.data.map((f) => (
              <option key={f.farm_id} value={f.farm_id}>
                {f.name} — {f.region}
              </option>
            ))}
          </NativeSelect>
        )}
      </CardContent>
    </Card>
  );
}

function ServerCard() {
  const t = useTranslations("settings");
  const health = useQuery({ queryKey: qk.health, queryFn: healthCheck, enabled: false, retry: false });

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Server className="size-5 text-secondary" /> {t("server")}
        </CardTitle>
        <CardDescription>
          {t("apiUrl")} :{" "}
          <code className="rounded bg-muted px-1.5 py-0.5 text-xs" dir="ltr">
            {apiBase() || t("notConfigured")}
          </code>
        </CardDescription>
      </CardHeader>
      <CardContent className="flex flex-wrap items-center gap-3">
        <Button variant="outline" onClick={() => health.refetch()} disabled={health.isFetching}>
          {health.isFetching && <Loader2 className="animate-spin" />} {t("check")}
        </Button>
        {!health.isFetching && health.isSuccess && (
          <span className="flex items-center gap-1.5 text-sm text-primary">
            <CheckCircle2 className="size-4" /> {t("online", { service: health.data.service, version: health.data.version })}
          </span>
        )}
        {!health.isFetching && health.isError && (
          <span className="flex items-center gap-1.5 text-sm text-critical">
            <XCircle className="size-4" /> {t("offline")}
          </span>
        )}
      </CardContent>
    </Card>
  );
}
