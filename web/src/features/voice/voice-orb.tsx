"use client";

import { Loader2, Mic, Square, Volume2 } from "lucide-react";
import { cn } from "@/lib/utils";

export type VoiceState = "idle" | "listening" | "thinking" | "speaking";

/** The "Jarvis" orb: grows with the voice level, colour per state. Click = main action. */
export function VoiceOrb({
  state,
  level,
  onClick,
  label,
}: {
  state: VoiceState;
  level: number;
  onClick: () => void;
  label: string;
}) {
  const scale = state === "listening" ? 1 + level * 0.45 : state === "speaking" ? 1.08 : 1;
  const Icon = state === "thinking" ? Loader2 : state === "speaking" ? Volume2 : state === "listening" ? Square : Mic;

  return (
    <div className="relative grid size-64 place-items-center">
      <span
        className={cn(
          "absolute inset-6 rounded-full blur-2xl transition-colors duration-500",
          state === "idle" && "bg-secondary/25",
          state === "listening" && "bg-critical/30",
          state === "thinking" && "bg-warning/35",
          state === "speaking" && "bg-primary/40",
        )}
        style={{ transform: `scale(${scale})`, transition: "transform 90ms linear" }}
        aria-hidden
      />
      {(state === "speaking" || state === "thinking") && (
        <span className="absolute inset-10 animate-ping rounded-full border-2 border-primary/30" aria-hidden />
      )}
      <button
        type="button"
        onClick={onClick}
        aria-label={label}
        className={cn(
          "relative grid size-40 place-items-center rounded-full text-white shadow-xl outline-none transition-colors focus-visible:ring-4 focus-visible:ring-ring",
          state === "idle" && "bg-gradient-to-br from-secondary to-primary hover:brightness-110",
          state === "listening" && "bg-gradient-to-br from-critical to-[#b03a36]",
          state === "thinking" && "bg-gradient-to-br from-warning to-[#c98a14]",
          state === "speaking" && "bg-gradient-to-br from-primary to-[#1f3d27]",
        )}
        style={{ transform: `scale(${state === "listening" ? 1 + level * 0.15 : 1})`, transition: "transform 90ms linear" }}
      >
        <Icon className={cn("size-14", state === "thinking" && "animate-spin")} aria-hidden />
      </button>
    </div>
  );
}
