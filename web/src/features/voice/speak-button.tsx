"use client";

import { useEffect, useRef, useState } from "react";
import { Loader2, Square, Volume2 } from "lucide-react";
import { useTranslations } from "next-intl";
import { toast } from "sonner";
import { useErrorMessage } from "@/components/common/error-state";
import { voiceApi } from "@/lib/api/endpoints";

const VOICE_KEY = "oliveshield.voice";
let current: HTMLAudioElement | null = null; // only one answer speaks at a time

/** Reads a text aloud with the Tunisian Tapra voice chosen on the voice page. */
export function SpeakButton({ text }: { text: string }) {
  const t = useTranslations("voice");
  const errorMessage = useErrorMessage();
  const [state, setState] = useState<"idle" | "loading" | "playing">("idle");
  const audio = useRef<HTMLAudioElement | null>(null);

  useEffect(() => () => audio.current?.pause(), []);

  const onClick = async () => {
    if (state === "playing") {
      audio.current?.pause();
      return setState("idle");
    }
    if (state === "loading") return;
    current?.pause();
    setState("loading");
    try {
      const blob = await voiceApi.speak(text, window.localStorage.getItem(VOICE_KEY) ?? undefined);
      const el = new Audio(URL.createObjectURL(blob));
      audio.current = el;
      current = el;
      el.onended = el.onpause = () => setState("idle");
      await el.play();
      setState("playing");
    } catch (e) {
      setState("idle");
      toast.error(errorMessage(e));
    }
  };

  const Icon = state === "loading" ? Loader2 : state === "playing" ? Square : Volume2;
  return (
    <button
      type="button"
      onClick={onClick}
      className="inline-flex items-center gap-1 rounded-md px-1.5 py-0.5 text-xs text-primary hover:bg-leaf"
      aria-label={state === "playing" ? t("stop") : t("listen")}
    >
      <Icon className={`size-3.5 ${state === "loading" ? "animate-spin" : ""}`} aria-hidden />
      {state === "playing" ? t("stop") : t("listen")}
    </button>
  );
}
