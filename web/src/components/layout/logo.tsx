import Link from "next/link";
import { OliveMark } from "@/components/brand/olive-mark";
import { cn } from "@/lib/utils";

export function Logo({ className, compact, tone = "dark" }: { className?: string; compact?: boolean; tone?: "dark" | "light" }) {
  return (
    <Link href="/dashboard" className={cn("flex items-center gap-2.5", className)}>
      <OliveMark className="size-10 drop-shadow-sm" />
      {!compact && (
        <span className="leading-tight">
          <span className={cn("block text-lg font-extrabold tracking-tight", tone === "light" ? "text-white" : "text-primary")}>
            Sen<span className={tone === "light" ? "text-[#C7DA74]" : "text-secondary"}>ya</span>
          </span>
          <span className={cn("block text-[10px] font-medium uppercase tracking-[0.18em]", tone === "light" ? "text-white/55" : "text-muted-foreground")}>
            Smart olive farming
          </span>
        </span>
      )}
    </Link>
  );
}
