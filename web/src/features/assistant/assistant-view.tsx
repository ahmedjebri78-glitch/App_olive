"use client";

import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { useSearchParams } from "next/navigation";
import { useMutation, useQuery } from "@tanstack/react-query";
import { AudioLines, Bot, Loader2, SendHorizontal, Trash2 } from "lucide-react";
import { useTranslations } from "next-intl";
import { toast } from "sonner";
import { useErrorMessage } from "@/components/common/error-state";
import { PageHeader } from "@/components/common/page-header";
import { QueryView } from "@/components/common/query-view";
import { ListSkeleton } from "@/components/common/skeletons";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Textarea } from "@/components/ui/textarea";
import { chatbotApi } from "@/lib/api/endpoints";
import { qk } from "@/lib/api/query-keys";
import type { ChatHistory } from "@/lib/api/types";
import { useFarm } from "@/providers/farm-provider";
import { MessageBubble, type UiMessage } from "./message-bubble";

const suggestionKeys = ["s1", "s5", "s2", "s3", "s4"] as const;

export function AssistantView() {
  const t = useTranslations("assistant");
  const { farmId } = useFarm();
  // Always load fresh on entry: messages sent earlier in this session live only in local state.
  const history = useQuery({
    queryKey: qk.chat(farmId),
    queryFn: () => chatbotApi.history(farmId),
    staleTime: 0,
    gcTime: 0,
  });

  return (
    <>
      <PageHeader
        title={t("title")}
        description={t("subtitle")}
        actions={
          <Button asChild>
            <Link href="/voice">
              <AudioLines /> {t("voiceMode")}
            </Link>
          </Button>
        }
      />
      <QueryView query={history} skeleton={<ListSkeleton rows={3} />}>
        {(data) => <Chat key={`${farmId}:${data.conversation_id}`} history={data} />}
      </QueryView>
    </>
  );
}

function Chat({ history }: { history: ChatHistory }) {
  const t = useTranslations("assistant");
  const tc = useTranslations("common");
  const errorMessage = useErrorMessage();
  const params = useSearchParams();
  const { farmId } = useFarm();

  const [messages, setMessages] = useState<UiMessage[]>(() =>
    history.messages.map((m) => ({
      id: m.id,
      role: m.role,
      content: m.content,
      sources: m.rag_sources,
      isDemo: m.role === "assistant" && m.is_demo_mode,
    })),
  );
  const [conversationId, setConversationId] = useState<string | null>(
    history.conversation_id === "new" ? null : history.conversation_id,
  );
  const [input, setInput] = useState("");
  const endRef = useRef<HTMLDivElement>(null);
  const autoSent = useRef(false);

  const send = useMutation({
    mutationFn: ({ text, analysisId }: { text: string; analysisId?: string }) =>
      chatbotApi.send({
        message: text,
        analysis_id: analysisId ?? null,
        farm_id: farmId,
        conversation_id: conversationId,
        // "auto": the server detects French / Arabic / English / Tunisian Darija from the message itself.
        preferred_language: "auto",
        include_farm_context: true,
      }),
    onMutate: ({ text }) => {
      const id = `local-${Date.now()}`;
      setMessages((m) => [...m, { id, role: "user", content: text }]);
      return { id };
    },
    onSuccess: (res) => {
      setConversationId(res.conversation_id);
      setMessages((m) => [
        ...m,
        {
          id: `${res.conversation_id}-${res.created_at}`,
          role: "assistant",
          content: res.reply,
          sources: res.rag_sources,
          safetyNote: res.safety_note,
          isDemo: res.is_demo_mode,
        },
      ]);
    },
    onError: (e, _text, ctx) => {
      setMessages((m) => m.map((msg) => (msg.id === ctx?.id ? { ...msg, failed: true } : msg)));
      toast.error(errorMessage(e));
    },
  });

  const clear = useMutation({
    mutationFn: () => chatbotApi.clear(farmId),
    onSuccess: () => {
      toast.success(t("cleared"));
      setMessages([]);
      setConversationId(null);
    },
    onError: (e) => toast.error(errorMessage(e)),
  });

  const submit = (text: string, analysisId?: string) => {
    const trimmed = text.trim();
    if (!trimmed || send.isPending) return;
    setInput("");
    send.mutate({ text: trimmed, analysisId });
  };

  // "Ask AI" from a scan result arrives as ?q=…&analysis=… and is sent once, with that scan attached.
  useEffect(() => {
    const q = params.get("q");
    if (q && !autoSent.current) {
      autoSent.current = true;
      submit(q, params.get("analysis") ?? undefined);
      window.history.replaceState(null, "", "/assistant");
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [messages.length, send.isPending]);

  return (
    <Card className="flex h-[calc(100dvh-15rem)] min-h-[420px] flex-col overflow-hidden lg:h-[calc(100dvh-12rem)]">
      <div className="flex items-center justify-end border-b border-border px-4 py-2">
        <Button
          variant="ghost"
          size="sm"
          disabled={!messages.length || clear.isPending}
          onClick={() => window.confirm(t("clearConfirm")) && clear.mutate()}
        >
          {clear.isPending ? <Loader2 className="animate-spin" /> : <Trash2 />} {t("clear")}
        </Button>
      </div>

      <div className="flex-1 space-y-4 overflow-y-auto bg-background/50 p-4" aria-live="polite">
        {messages.length === 0 && !send.isPending ? (
          <div className="flex h-full flex-col items-center justify-center gap-4 text-center">
            <span className="rounded-full bg-leaf p-4">
              <Bot className="size-8 text-primary" aria-hidden />
            </span>
            <div className="space-y-1">
              <p className="font-semibold">{t("emptyTitle")}</p>
              <p className="max-w-sm text-sm text-muted-foreground">{t("emptyText")}</p>
              <p className="max-w-sm text-xs text-muted-foreground">{t("darijaHint")}</p>
            </div>
          </div>
        ) : (
          messages.map((m) => <MessageBubble key={m.id} message={m} />)
        )}
        {send.isPending && (
          <p className="flex items-center gap-2 text-sm text-muted-foreground">
            <Loader2 className="size-4 animate-spin" /> {t("thinking")}
          </p>
        )}
        <div ref={endRef} />
      </div>

      <div className="space-y-3 border-t border-border bg-card p-3">
        <div className="flex gap-2 overflow-x-auto pb-1" aria-label={t("suggested")}>
          {suggestionKeys.map((k) => (
            <Button
              key={k}
              size="sm"
              variant="soft"
              className="shrink-0 rounded-full"
              disabled={send.isPending}
              onClick={() => submit(t(`suggestions.${k}`))}
            >
              {t(`suggestions.${k}`)}
            </Button>
          ))}
        </div>
        <form
          className="flex items-end gap-2"
          onSubmit={(e) => {
            e.preventDefault();
            submit(input);
          }}
        >
          <Textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter" && !e.shiftKey) {
                e.preventDefault();
                submit(input);
              }
            }}
            placeholder={t("placeholder")}
            maxLength={2000}
            rows={1}
            className="min-h-10 resize-none"
            dir="auto"
          />
          <Button type="submit" size="icon" disabled={!input.trim() || send.isPending} aria-label={tc("send")}>
            <SendHorizontal className="rtl:rotate-180" />
          </Button>
        </form>
      </div>
    </Card>
  );
}
