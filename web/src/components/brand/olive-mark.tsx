import { useId } from "react";
import { cn } from "@/lib/utils";

/** Senya mark: an olive branch (leaves + one green and one ripe olive) on a green tile. */
export function OliveMark({ className, plain = false }: { className?: string; plain?: boolean }) {
  const id = useId().replace(/:/g, "");
  return (
    <svg viewBox="0 0 48 48" className={cn("size-9", className)} role="img" aria-label="Senya">
      <defs>
        <linearGradient id={`bg-${id}`} x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#7FAE57" />
          <stop offset="1" stopColor="#24452D" />
        </linearGradient>
        <linearGradient id={`leaf-${id}`} x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#F3F8EC" />
          <stop offset="1" stopColor="#C9DFB4" />
        </linearGradient>
        <radialGradient id={`ripe-${id}`} cx="0.35" cy="0.3" r="0.8">
          <stop offset="0" stopColor="#6B5B7B" />
          <stop offset="1" stopColor="#241B2C" />
        </radialGradient>
        <radialGradient id={`green-${id}`} cx="0.35" cy="0.3" r="0.8">
          <stop offset="0" stopColor="#E3EE9E" />
          <stop offset="1" stopColor="#9DB84A" />
        </radialGradient>
      </defs>
      {!plain && <rect width="48" height="48" rx="13" fill={`url(#bg-${id})`} />}
      <path d="M11 37 C 18 30, 26 22, 38 10" fill="none" stroke="#F3F8EC" strokeWidth="2.2" strokeLinecap="round" />
      <g fill={`url(#leaf-${id})`}>
        <path d="M30 18 C 33 11, 39 9, 41 9 C 40 13, 36 18, 30 18 Z" />
        <path d="M24 24 C 22 17, 25 12, 27 10 C 29 14, 28 20, 24 24 Z" />
        <path d="M25 22 C 31 21, 36 24, 37 26 C 33 28, 28 26, 25 22 Z" />
        <path d="M17 31 C 14 25, 16 20, 18 18 C 21 22, 20 27, 17 31 Z" />
      </g>
      <ellipse cx="20" cy="35" rx="3.6" ry="4.6" transform="rotate(-25 20 35)" fill={`url(#ripe-${id})`} />
      <ellipse cx="29" cy="30.5" rx="3.3" ry="4.3" transform="rotate(-25 29 30.5)" fill={`url(#green-${id})`} />
      <path d="M20 31 L 19 29.6 M 29 26.6 L 28.2 25" stroke="#F3F8EC" strokeWidth="1.2" strokeLinecap="round" />
    </svg>
  );
}
