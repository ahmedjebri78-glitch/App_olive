"use client";

import { useFormatter } from "next-intl";

export function useFormat() {
  const f = useFormatter();
  return {
    dateTime: (iso: string | null | undefined) =>
      iso ? f.dateTime(new Date(iso), { dateStyle: "medium", timeStyle: "short" }) : "—",
    date: (iso: string | null | undefined) => (iso ? f.dateTime(new Date(iso), { dateStyle: "medium" }) : "—"),
    relative: (iso: string) => f.relativeTime(new Date(iso)),
    number: (n: number | null | undefined, digits = 1) =>
      n === null || n === undefined || Number.isNaN(n) ? "—" : f.number(n, { maximumFractionDigits: digits }),
    percent: (n: number | null | undefined) =>
      n === null || n === undefined ? "—" : `${f.number(n, { maximumFractionDigits: 1 })} %`,
  };
}
