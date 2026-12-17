"use client";

import Link from "next/link";
import { AudioLines, Bot, CloudSun, Cpu, ScanLine, Wheat } from "lucide-react";
import { useTranslations } from "next-intl";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

const actions = [
  { href: "/scan", key: "qaScan", icon: ScanLine, primary: true },
  { href: "/voice", key: "qaVoice", icon: AudioLines },
  { href: "/assistant", key: "qaAsk", icon: Bot },
  { href: "/weather", key: "qaWeather", icon: CloudSun },
  { href: "/nodes", key: "qaNodes", icon: Cpu },
  { href: "/harvest", key: "qaHarvest", icon: Wheat },
] as const;

export function QuickActions() {
  const t = useTranslations("dashboard");
  return (
    <Card>
      <CardHeader>
        <CardTitle>{t("quickActions")}</CardTitle>
      </CardHeader>
      <CardContent className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-6">
        {actions.map(({ href, key, icon: Icon, ...rest }) => (
          <Link
            key={href}
            href={href}
            className={
              "primary" in rest
                ? "card-hover flex flex-col items-start gap-3 rounded-xl bg-gradient-to-br from-secondary to-primary p-4 text-primary-foreground shadow-md shadow-primary/20"
                : "card-hover flex flex-col items-start gap-3 rounded-xl border border-secondary/15 bg-leaf p-4 text-primary"
            }
          >
            <Icon className="size-6" aria-hidden />
            <span className="text-sm font-semibold">{t(key)}</span>
          </Link>
        ))}
      </CardContent>
    </Card>
  );
}
