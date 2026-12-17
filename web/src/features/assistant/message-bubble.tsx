"use client";

import { BookOpen, ShieldCheck } from "lucide-react";
import { useTranslations } from "next-intl";
import { DemoBadge } from "@/components/common/demo-badge";
import { SimpleMarkdown } from "@/components/common/simple-markdown";
import type { RagSource } from "@/lib/api/types";
import { cn } from "@/lib/utils";
import { SpeakButton } from "@/features/voice/speak-button";

export interface UiMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  sources?: RagSource[];
  safetyNote?: string;
  isDemo?: boolean;
  failed?: boolean;
}

export function MessageBubble({ message: m }: { message: UiMessage }) {
  const t = useTranslations("assistant");
  const mine = m.role === "user";

  return (
    <div className={cn("flex", mine ? "justify-end" : "justify-start")}>
      <div
        className={cn(
          "max-w-[85%] space-y-2 rounded-2xl px-4 py-3 text-sm shadow-sm",
          mine ? "rounded-ee-sm bg-primary text-primary-foreground" : "rounded-es-sm border border-border bg-card",
          m.failed && "opacity-60",
        )}
      >
        {!mine && (
          <div className="flex items-center gap-2 text-xs font-semibold text-primary">
            {t("bot")} <DemoBadge show={!!m.isDemo} />
            <span className="ms-auto">
              <SpeakButton text={m.content} />
            </span>
          </div>
        )}
        {mine ? (
          <p className="whitespace-pre-wrap leading-relaxed" dir="auto">
            {m.content}
          </p>
        ) : (
          <SimpleMarkdown text={m.content} />
        )}
        {m.failed && <p className="text-xs">{t("sendError")}</p>}
        {m.safetyNote && (
          <p className="flex gap-1.5 rounded-md bg-leaf p-2 text-xs text-primary" dir="auto">
            <ShieldCheck className="mt-0.5 size-3.5 shrink-0" aria-hidden /> {m.safetyNote}
          </p>
        )}
        {!!m.sources?.length && (
          <div className="space-y-1 border-t border-border pt-2">
            <p className="flex items-center gap-1 text-xs font-medium text-muted-foreground">
              <BookOpen className="size-3.5" aria-hidden /> {t("sources")}
            </p>
            <ul className="space-y-0.5 text-xs">
              {m.sources.map((s) => (
                <li key={s.doc_key}>
                  {s.reference_url ? (
                    <a href={s.reference_url} target="_blank" rel="noopener noreferrer" className="text-primary hover:underline">
                      {s.title}
                    </a>
                  ) : (
                    s.title
                  )}
                  <span className="text-muted-foreground"> · {s.source}</span>
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>
    </div>
  );
}
