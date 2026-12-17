"use client";

import Link from "next/link";
import { useCallback, useEffect, useRef, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { MessageSquareText, Repeat } from "lucide-react";
import { useTranslations } from "next-intl";
import { toast } from "sonner";
import { DemoBadge } from "@/components/common/demo-badge";
import { useErrorMessage } from "@/components/common/error-state";
import { PageHeader } from "@/components/common/page-header";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { NativeSelect } from "@/components/ui/native-select";
import { ApiError } from "@/lib/api/client";
import { voiceApi } from "@/lib/api/endpoints";
import { cn } from "@/lib/utils";
import { useFarm } from "@/providers/farm-provider";
import { useRecorder } from "./use-recorder";
import { VoiceOrb, type VoiceState } from "./voice-orb";

interface Turn {
  id: number;
  you: string;
  bot: string;
  demo: boolean;
}

const VOICE_KEY = "oliveshield.voice";

export function VoiceView() {
  const t = useTranslations("voice");
  const errorMessage = useErrorMessage();
  const { farmId } = useFarm();
  const recorder = useRecorder();
  const voices = useQuery({ queryKey: ["tapra-voices"], queryFn: voiceApi.voices, staleTime: Infinity });

  const [state, setState] = useState<VoiceState>("idle");
  const [handsFree, setHandsFree] = useState(true);
  const [voice, setVoice] = useState("youssef");
  const [turns, setTurns] = useState<Turn[]>([]);
  const conversationId = useRef<string | null>(null);
  const audioRef = useRef<HTMLAudioElement | null>(null);
  const active = useRef(true); // false once the user stops the session or leaves the page
  const handsFreeRef = useRef(handsFree);
  handsFreeRef.current = handsFree;

  useEffect(() => {
    const saved = window.localStorage.getItem(VOICE_KEY);
    if (saved) setVoice(saved);
    return () => {
      active.current = false;
      audioRef.current?.pause();
    };
  }, []);

  const play = (base64: string, mime: string) =>
    new Promise<void>((resolve) => {
      const audio = new Audio(`data:${mime};base64,${base64}`);
      audioRef.current = audio;
      audio.onended = () => resolve();
      audio.onerror = () => resolve();
      audio.play().catch(() => resolve());
    });

  const listen = useCallback(async () => {
    active.current = true;
    setState("listening");
    let result;
    try {
      result = await recorder.start(); // called synchronously from the click: keeps the mic/audio unlocked
    } catch (e) {
      setState("idle");
      const name = (e as Error)?.name;
      toast.error(name === "NotAllowedError" || name === "SecurityError" ? t("micDenied") : t("micError"));
      return;
    }
    if (!active.current || result.kind === "cancelled") return setState("idle");
    if (result.kind === "silence") {
      setState("idle");
      toast.info(t("noSpeech"));
      return;
    }

    setState("thinking");
    try {
      const res = await voiceApi.converse(result.blob, farmId, conversationId.current, voice);
      conversationId.current = res.conversation_id;
      setTurns((prev) => [...prev, { id: Date.now(), you: res.transcript, bot: res.reply, demo: res.is_demo_mode }]);
      if (res.tts_error) toast.warning(`${t("ttsFailed")} (${res.tts_error})`);
      if (res.audio_base64 && active.current) {
        setState("speaking");
        await play(res.audio_base64, res.audio_mime);
      }
    } catch (e) {
      const noSpeech = e instanceof ApiError && e.status === 422;
      toast.error(noSpeech ? t("noSpeech") : errorMessage(e));
      setState("idle");
      return;
    }
    if (active.current && handsFreeRef.current) void listen();
    else setState("idle");
  }, [farmId, voice, recorder, errorMessage, t]);

  const onOrb = () => {
    if (state === "idle") return void listen();
    if (state === "listening") return recorder.stop(); // send now
    if (state === "speaking") {
      audioRef.current?.pause(); // interrupt and talk again
      audioRef.current?.dispatchEvent(new Event("ended"));
    }
  };

  const stopSession = () => {
    active.current = false;
    recorder.cancel();
    audioRef.current?.pause();
    audioRef.current?.dispatchEvent(new Event("ended"));
    setState("idle");
  };

  const status = {
    idle: t("tapToTalk"),
    listening: t("listening"),
    thinking: t("thinking"),
    speaking: t("speaking"),
  }[state];

  return (
    <>
      <PageHeader
        title={t("title")}
        description={t("subtitle")}
        actions={
          <Button variant="outline" asChild>
            <Link href="/assistant">
              <MessageSquareText /> {t("textChat")}
            </Link>
          </Button>
        }
      />
      <div className="grid gap-4 lg:grid-cols-[1fr_380px]">
        <Card className="flex flex-col items-center gap-4 bg-gradient-to-b from-card to-leaf/40 px-4 py-8">
          <VoiceOrb state={state} level={recorder.level} onClick={onOrb} label={status} />
          <p className="text-lg font-semibold" aria-live="polite">
            {status}
          </p>
          <p className="max-w-md text-center text-sm text-muted-foreground">{t("hint")}</p>
          <div className="flex flex-wrap items-center justify-center gap-3">
            <Button
              variant={handsFree ? "soft" : "outline"}
              size="sm"
              aria-pressed={handsFree}
              onClick={() => setHandsFree((v) => !v)}
            >
              <Repeat /> {handsFree ? t("handsFreeOn") : t("handsFreeOff")}
            </Button>
            {state !== "idle" && (
              <Button variant="ghost" size="sm" onClick={stopSession}>
                {t("stop")}
              </Button>
            )}
            <div className="w-44">
              <NativeSelect
                aria-label={t("voice")}
                value={voice}
                disabled={state !== "idle"}
                onChange={(e) => {
                  setVoice(e.target.value);
                  window.localStorage.setItem(VOICE_KEY, e.target.value);
                }}
              >
                {(voices.data?.data ?? [{ name: "youssef", gender: "male", description: "" }]).map((v) => (
                  <option key={v.name} value={v.name}>
                    {v.name.charAt(0).toUpperCase() + v.name.slice(1)} · {v.gender === "female" ? "♀" : "♂"}
                  </option>
                ))}
              </NativeSelect>
            </div>
          </div>
        </Card>

        <Card className="flex max-h-[560px] flex-col overflow-hidden">
          <div className="border-b border-border px-4 py-3 text-sm font-semibold">{t("conversation")}</div>
          <div className="flex-1 space-y-4 overflow-y-auto p-4">
            {turns.length === 0 ? (
              <p className="text-center text-sm text-muted-foreground">{t("empty")}</p>
            ) : (
              turns.map((turn) => (
                <div key={turn.id} className="space-y-2">
                  <p className="ms-auto w-fit max-w-[90%] rounded-2xl rounded-ee-sm bg-primary px-3 py-2 text-sm text-primary-foreground" dir="auto">
                    {turn.you}
                  </p>
                  <div className={cn("w-fit max-w-[90%] space-y-1 rounded-2xl rounded-es-sm border border-border bg-card px-3 py-2 text-sm")}>
                    <DemoBadge show={turn.demo} />
                    <p className="whitespace-pre-wrap" dir="auto">
                      {turn.bot}
                    </p>
                  </div>
                </div>
              ))
            )}
          </div>
        </Card>
      </div>
    </>
  );
}
