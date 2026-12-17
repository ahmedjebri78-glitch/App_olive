"use client";

import Link from "next/link";
import { AudioLines, MapPin, ScanLine, Sprout, TreeDeciduous } from "lucide-react";
import { useTranslations } from "next-intl";
import { OliveBranchArt } from "@/components/brand/olive-branch-art";
import { DemoBadge } from "@/components/common/demo-badge";
import { useFormat } from "@/components/common/use-format";
import { Button } from "@/components/ui/button";
import type { DashboardOverview } from "@/lib/api/types";

export function HeroBanner({ name, data }: { name?: string; data?: DashboardOverview }) {
  const t = useTranslations("dashboard");
  const fmt = useFormat();
  const farm = data?.farm;

  return (
    <section className="hero-surface relative mb-6 overflow-hidden rounded-3xl p-6 text-white shadow-xl shadow-primary/20 sm:p-8">
      <OliveBranchArt className="absolute -bottom-6 end-0 h-56 w-72 text-[#C7DA74] opacity-80 sm:h-64 sm:w-80 rtl:-scale-x-100" />
      <div className="relative max-w-2xl space-y-4">
        <div className="flex flex-wrap items-center gap-2 text-xs font-medium text-white/70">
          <span>{fmt.date(new Date().toISOString())}</span>
          {data && <DemoBadge show={data.is_demo_mode || data.is_simulated_sensors} className="border-white/30 bg-white/15 text-white" />}
        </div>
        <div>
          <h1 className="text-3xl font-extrabold tracking-tight sm:text-4xl">
            {name ? t("greeting", { name }) : t("greetingAnon")} <span aria-hidden>🫒</span>
          </h1>
          <p className="mt-1 text-white/75">{t("heroText")}</p>
        </div>
        {farm && (
          <div className="flex flex-wrap gap-2 text-sm">
            <Chip icon={<Sprout className="size-4" />}>{farm.name}</Chip>
            <Chip icon={<MapPin className="size-4" />}>{farm.region}</Chip>
            <Chip icon={<TreeDeciduous className="size-4" />}>
              {t("totalTrees", { count: farm.total_trees })} · {fmt.number(farm.area_hectares, 1)} ha
            </Chip>
            <Chip>
              {t("healthScore")} <b className="ms-1 text-[#C7DA74]">{farm.health_score}/100</b>
            </Chip>
          </div>
        )}
        <div className="flex flex-wrap gap-2 pt-1">
          <Button asChild className="bg-[#C7DA74] text-[#1F3A27] hover:bg-[#d5e58c]">
            <Link href="/scan">
              <ScanLine /> {t("qaScan")}
            </Link>
          </Button>
          <Button asChild variant="outline" className="border-white/30 bg-white/10 text-white hover:bg-white/20 hover:text-white">
            <Link href="/voice">
              <AudioLines /> {t("qaVoice")}
            </Link>
          </Button>
        </div>
      </div>
    </section>
  );
}

function Chip({ icon, children }: { icon?: React.ReactNode; children: React.ReactNode }) {
  return (
    <span className="inline-flex items-center gap-1.5 rounded-full border border-white/15 bg-white/10 px-3 py-1 backdrop-blur">
      {icon}
      {children}
    </span>
  );
}
