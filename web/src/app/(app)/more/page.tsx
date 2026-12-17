"use client";

import Link from "next/link";
import { ChevronRight, LogOut } from "lucide-react";
import { useTranslations } from "next-intl";
import { PageHeader } from "@/components/common/page-header";
import { accountNav, bottomNav, mainNav } from "@/components/layout/nav-items";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { useAuth } from "@/providers/auth-provider";

export default function MorePage() {
  const t = useTranslations("more");
  const tn = useTranslations("nav");
  const { signOut } = useAuth();
  const items = [...mainNav.filter((i) => !bottomNav.includes(i.href)), ...accountNav];

  return (
    <>
      <PageHeader title={t("title")} description={t("subtitle")} />
      <Card className="divide-y divide-border overflow-hidden">
        {items.map(({ href, key, icon: Icon }) => (
          <Link key={href} href={href} className="flex items-center gap-3 px-4 py-3.5 transition-colors hover:bg-leaf/50">
            <span className="grid size-9 place-items-center rounded-md bg-leaf text-primary">
              <Icon className="size-[18px]" aria-hidden />
            </span>
            <span className="flex-1 font-medium">{tn(key)}</span>
            <ChevronRight className="size-4 text-muted-foreground rtl:rotate-180" aria-hidden />
          </Link>
        ))}
      </Card>
      <Button variant="outline" className="mt-4 w-full" onClick={signOut}>
        <LogOut className="rtl:rotate-180" /> {tn("logout")}
      </Button>
    </>
  );
}
