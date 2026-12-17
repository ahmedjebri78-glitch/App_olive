import { cn } from "@/lib/utils";

/** Large decorative olive branch for hero banners (leaves use currentColor). */
export function OliveBranchArt({ className }: { className?: string }) {
  const leaves: [number, number, number, number][] = [
    [58, 150, -50, 1.05], [92, 126, 32, 0.95], [118, 104, -48, 1.1], [152, 86, 28, 1],
    [176, 64, -44, 0.95], [206, 50, 26, 0.9], [230, 30, -40, 0.85], [76, 170, 40, 0.8],
  ];
  return (
    <svg viewBox="0 0 280 220" className={cn("pointer-events-none select-none", className)} aria-hidden>
      <path d="M20 210 C 80 160, 150 110, 262 18" fill="none" stroke="currentColor" strokeOpacity=".55" strokeWidth="4" strokeLinecap="round" />
      {leaves.map(([x, y, r, s], i) => (
        <path
          key={i}
          d="M0 0 C 10 -14, 36 -18, 52 -14 C 40 -2, 16 6, 0 0 Z"
          transform={`translate(${x} ${y}) rotate(${r}) scale(${s})`}
          fill="currentColor"
          fillOpacity={0.28 + (i % 3) * 0.12}
        />
      ))}
      <ellipse cx="104" cy="150" rx="11" ry="14" transform="rotate(-25 104 150)" fill="#2B2236" fillOpacity=".85" />
      <ellipse cx="138" cy="128" rx="10" ry="13" transform="rotate(-25 138 128)" fill="#C7DA74" fillOpacity=".9" />
      <ellipse cx="186" cy="92" rx="9" ry="12" transform="rotate(-25 186 92)" fill="#9DB84A" fillOpacity=".85" />
      <circle cx="100" cy="145" r="3" fill="#fff" fillOpacity=".35" />
      <circle cx="134" cy="123" r="2.6" fill="#fff" fillOpacity=".45" />
    </svg>
  );
}
