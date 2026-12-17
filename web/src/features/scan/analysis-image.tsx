"use client";

import { ImageOff } from "lucide-react";
import { useTranslations } from "next-intl";
import type { AffectedRegion } from "@/lib/api/types";

/** Uploaded photo with the model's suspected regions drawn as boxes (coordinates are 0–1 fractions). */
export function AnalysisImage({ url, regions }: { url?: string; regions: AffectedRegion[] }) {
  const t = useTranslations("result");
  if (!url) {
    return (
      <div className="flex aspect-[4/3] flex-col items-center justify-center gap-2 rounded-xl bg-muted text-sm text-muted-foreground">
        <ImageOff className="size-8" aria-hidden />
        {t("noImage")}
      </div>
    );
  }
  return (
    <div className="relative overflow-hidden rounded-xl bg-muted" dir="ltr">
      {/* eslint-disable-next-line @next/next/no-img-element -- local object URL */}
      <img src={url} alt="" className="block w-full" />
      {regions.map((r, i) => (
        <div
          key={i}
          title={r.label}
          className="absolute rounded-md border-2 border-critical"
          style={{
            left: `${r.x * 100}%`,
            top: `${r.y * 100}%`,
            width: `${r.width * 100}%`,
            height: `${r.height * 100}%`,
            background: `rgba(217,83,79,${0.08 + r.intensity * 0.2})`,
          }}
        />
      ))}
    </div>
  );
}
