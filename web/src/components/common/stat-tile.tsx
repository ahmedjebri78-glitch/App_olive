import type { LucideIcon } from "lucide-react";
import { cn } from "@/lib/utils";

export function StatTile({
  icon: Icon,
  label,
  value,
  unit,
  hint,
  tone = "default",
  className,
}: {
  icon?: LucideIcon;
  label: string;
  value: React.ReactNode;
  unit?: string;
  hint?: React.ReactNode;
  tone?: "default" | "warning" | "critical";
  className?: string;
}) {
  return (
    <div
      className={cn(
        "rounded-lg border bg-card p-4",
        tone === "warning" && "border-warning/50 bg-warning-soft/50",
        tone === "critical" && "border-critical/40 bg-critical-soft/50",
        tone === "default" && "border-border/70",
        className,
      )}
    >
      <div className="flex items-center gap-2 text-xs font-medium text-muted-foreground">
        {Icon && <Icon className="size-4 text-secondary" aria-hidden />}
        <span className="truncate">{label}</span>
      </div>
      <div className="mt-2 flex items-baseline gap-1">
        <span className="text-2xl font-semibold tabular-nums text-foreground">{value}</span>
        {unit && <span className="text-sm text-muted-foreground">{unit}</span>}
      </div>
      {hint && <div className="mt-1 text-xs text-muted-foreground">{hint}</div>}
    </div>
  );
}
