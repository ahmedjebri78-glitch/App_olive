"use client";

import { useRef } from "react";
import { Camera, ImageUp, X } from "lucide-react";
import { useTranslations } from "next-intl";
import { Button } from "@/components/ui/button";

export const ACCEPTED_TYPES = ["image/jpeg", "image/png", "image/webp"];
export const MAX_BYTES = 10 * 1024 * 1024;

export function ImagePicker({
  previewUrl,
  onPick,
  onClear,
}: {
  previewUrl: string | null;
  onPick: (file: File) => void;
  onClear: () => void;
}) {
  const t = useTranslations("scan");
  const cameraRef = useRef<HTMLInputElement>(null);
  const uploadRef = useRef<HTMLInputElement>(null);

  const handle = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) onPick(file);
    e.target.value = ""; // allow picking the same file again
  };

  return (
    <div className="space-y-3">
      {previewUrl ? (
        <div className="relative overflow-hidden rounded-xl border border-border bg-muted">
          {/* eslint-disable-next-line @next/next/no-img-element -- local object URL preview */}
          <img src={previewUrl} alt="" className="max-h-80 w-full object-contain" />
          <Button
            size="icon"
            variant="outline"
            className="absolute end-3 top-3 size-8 rounded-full"
            onClick={onClear}
            aria-label={t("remove")}
          >
            <X />
          </Button>
        </div>
      ) : (
        <div className="flex flex-col items-center justify-center gap-2 rounded-xl border-2 border-dashed border-secondary/40 bg-leaf/40 p-8 text-center">
          <ImageUp className="size-10 text-secondary" aria-hidden />
          <p className="text-sm text-muted-foreground">{t("dropHint")}</p>
        </div>
      )}
      <div className="grid grid-cols-2 gap-3">
        <Button variant="secondary" onClick={() => cameraRef.current?.click()}>
          <Camera /> {t("takePhoto")}
        </Button>
        <Button variant="outline" onClick={() => uploadRef.current?.click()}>
          <ImageUp /> {t("upload")}
        </Button>
      </div>
      {/* capture opens the rear camera on mobile; desktop falls back to a file picker */}
      <input ref={cameraRef} type="file" accept={ACCEPTED_TYPES.join(",")} capture="environment" hidden onChange={handle} />
      <input ref={uploadRef} type="file" accept={ACCEPTED_TYPES.join(",")} hidden onChange={handle} />
    </div>
  );
}
