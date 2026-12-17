"use client";

import { riskColor } from "@/components/common/status-badges";
import type { RiskLevel } from "@/lib/api/types";

/** Semi-circular gauge for a 0–100 risk score. */
export function RiskGauge({ score, level, label }: { score: number; level: RiskLevel; label: string }) {
  const r = 80;
  const circumference = Math.PI * r;
  const value = Math.min(Math.max(score, 0), 100);
  return (
    <div className="relative mx-auto w-full max-w-[240px]" dir="ltr">
      <svg viewBox="0 0 200 112" className="w-full" role="img" aria-label={`${label}: ${Math.round(value)} / 100`}>
        <path d="M20 100 A80 80 0 0 1 180 100" fill="none" stroke="#EFF2EB" strokeWidth="16" strokeLinecap="round" />
        <path
          d="M20 100 A80 80 0 0 1 180 100"
          fill="none"
          stroke={riskColor[level]}
          strokeWidth="16"
          strokeLinecap="round"
          strokeDasharray={`${(value / 100) * circumference} ${circumference}`}
        />
      </svg>
      <div className="absolute inset-x-0 bottom-0 text-center">
        <span className="text-4xl font-bold tabular-nums">{Math.round(value)}</span>
        <span className="text-sm text-muted-foreground"> / 100</span>
      </div>
    </div>
  );
}
