"use client";

import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { ArrowLeft, ScanLine } from "lucide-react";
import { useTranslations } from "next-intl";
import { PageHeader } from "@/components/common/page-header";
import { QueryView } from "@/components/common/query-view";
import { CardSkeleton } from "@/components/common/skeletons";
import { Button } from "@/components/ui/button";
import { treesApi } from "@/lib/api/endpoints";
import { qk } from "@/lib/api/query-keys";
import { AddNoteForm } from "./add-note-form";
import { AnalysesTable } from "./analyses-table";
import { EnvironmentCard } from "./environment-card";
import { TreeInfoCard } from "./tree-info-card";

export function TreeView({ id }: { id: string }) {
  const t = useTranslations("tree");
  const tc = useTranslations("common");
  const query = useQuery({ queryKey: qk.tree(id), queryFn: () => treesApi.detail(id) });

  return (
    <>
      <Button variant="ghost" size="sm" className="mb-2 -ms-2" asChild>
        <Link href="/nodes">
          <ArrowLeft className="rtl:rotate-180" /> {tc("back")}
        </Link>
      </Button>
      <QueryView
        query={query}
        skeleton={
          <div className="grid gap-4 lg:grid-cols-3">
            <CardSkeleton lines={6} className="lg:col-span-2" />
            <CardSkeleton lines={4} />
          </div>
        }
      >
        {(detail) => (
          <>
            <PageHeader
              title={t("title", { code: detail.tree.tree_code })}
              description={detail.farm_name}
              actions={
                <>
                  <Button asChild>
                    <Link href={`/scan?tree=${encodeURIComponent(detail.tree.tree_code)}`}>
                      <ScanLine /> {t("scanTree")}
                    </Link>
                  </Button>
                </>
              }
            />
            <div className="grid gap-4 lg:grid-cols-3">
              <div className="space-y-4 lg:col-span-2">
                <TreeInfoCard detail={detail} />
                <AnalysesTable treeId={detail.tree.id} />
              </div>
              <div className="space-y-4">
                <EnvironmentCard env={detail.environmental_context} />
                <AddNoteForm treeId={detail.tree.id} />
              </div>
            </div>
          </>
        )}
      </QueryView>
    </>
  );
}
