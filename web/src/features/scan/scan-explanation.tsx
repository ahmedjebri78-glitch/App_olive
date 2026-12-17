"use client";

import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { Bot, MessagesSquare, RefreshCw, Sparkles } from "lucide-react";
import { useLocale, useTranslations } from "next-intl";
import { DemoBadge } from "@/components/common/demo-badge";
import { useErrorMessage } from "@/components/common/error-state";
import { SimpleMarkdown } from "@/components/common/simple-markdown";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { chatbotApi } from "@/lib/api/endpoints";
import { qk } from "@/lib/api/query-keys";
import type { Language } from "@/lib/api/types";
import { SpeakButton } from "@/features/voice/speak-button";

/** The assistant explains the scan right away: what is wrong, where on the photo, how serious, what to do. */
export function ScanExplanation({ analysisId }: { analysisId: string }) {
  const t = useTranslations("result");
  const locale = useLocale() as Language;
  const errorMessage = useErrorMessage();
  const query = useQuery({
    queryKey: qk.scanExplanation(analysisId, locale),
    queryFn: () => chatbotApi.explainScan(analysisId, locale),
    staleTime: Infinity, // one explanation per scan and language: no repeated LLM calls
    retry: 1,
  });

  return (
    <Card className="border-secondary/30 bg-gradient-to-br from-leaf/70 to-card">
      <CardHeader className="flex-row flex-wrap items-center justify-between gap-2 space-y-0">
        <CardTitle className="flex items-center gap-2 text-base">
          <Sparkles className="size-5 text-secondary" aria-hidden /> {t("aiExplains")}
        </CardTitle>
        <div className="flex items-center gap-2">
          <DemoBadge show={!!query.data?.is_demo_mode} />
          {query.data && <SpeakButton text={query.data.explanation} />}
        </div>
      </CardHeader>
      <CardContent className="space-y-4 text-sm">
        {query.isPending ? (
          <div className="space-y-2" aria-label={t("aiThinking")}>
            <p className="flex items-center gap-2 text-muted-foreground">
              <Bot className="size-4 animate-pulse" aria-hidden /> {t("aiThinking")}
            </p>
            <Skeleton className="h-4 w-11/12" />
            <Skeleton className="h-4 w-10/12" />
            <Skeleton className="h-4 w-8/12" />
          </div>
        ) : query.isError ? (
          <div className="flex flex-wrap items-center justify-between gap-2 rounded-lg bg-critical-soft p-3 text-critical">
            <span>{errorMessage(query.error)}</span>
            <Button size="sm" variant="outline" onClick={() => query.refetch()}>
              <RefreshCw /> {t("retry")}
            </Button>
          </div>
        ) : (
          <SimpleMarkdown text={query.data.explanation} />
        )}
        <Button variant="soft" size="sm" asChild>
          <Link href={`/assistant?analysis=${encodeURIComponent(analysisId)}&q=${encodeURIComponent(t("followUp"))}`}>
            <MessagesSquare /> {t("continueChat")}
          </Link>
        </Button>
      </CardContent>
    </Card>
  );
}
