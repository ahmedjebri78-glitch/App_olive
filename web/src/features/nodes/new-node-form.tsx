"use client";

import { useState } from "react";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { Loader2, Save, X } from "lucide-react";
import { useTranslations } from "next-intl";
import { toast } from "sonner";
import { useErrorMessage } from "@/components/common/error-state";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { nodesApi } from "@/lib/api/endpoints";
import { qk } from "@/lib/api/query-keys";
import type { PcbNode } from "@/lib/api/types";
import type { LatLng } from "@/lib/geo/polygon";

export function NewNodeForm({
  farmId,
  position,
  suggestedCode,
  onDone,
}: {
  farmId: string;
  position: LatLng;
  suggestedCode: string;
  onDone: (node: PcbNode | null) => void;
}) {
  const t = useTranslations("nodes");
  const errorMessage = useErrorMessage();
  const qc = useQueryClient();
  const [code, setCode] = useState(suggestedCode);
  const [name, setName] = useState("");

  const create = useMutation({
    mutationFn: () =>
      nodesApi.create({ farm_id: farmId, node_code: code.trim(), name: name.trim(), latitude: position[0], longitude: position[1] }),
    onSuccess: (node) => {
      toast.success(t("created", { code: node.node_code, count: node.trees.length }));
      qc.invalidateQueries({ queryKey: qk.nodes(farmId) });
      onDone(node);
    },
    onError: (e) => toast.error(errorMessage(e)),
  });

  return (
    <form
      className="space-y-3 rounded-xl border border-secondary/30 bg-leaf/50 p-4"
      onSubmit={(e) => {
        e.preventDefault();
        if (code.trim()) create.mutate();
      }}
    >
      <div>
        <p className="font-semibold text-primary">{t("newTitle")}</p>
        <p className="text-xs text-muted-foreground" dir="ltr">
          {position[0].toFixed(6)}, {position[1].toFixed(6)}
        </p>
      </div>
      <div className="grid gap-3 sm:grid-cols-2">
        <div className="space-y-1.5">
          <Label htmlFor="node-code">{t("code")}</Label>
          <Input id="node-code" value={code} onChange={(e) => setCode(e.target.value)} maxLength={32} required dir="ltr" />
          <p className="text-xs text-muted-foreground">{t("codeHint")}</p>
        </div>
        <div className="space-y-1.5">
          <Label htmlFor="node-name">{t("name")}</Label>
          <Input id="node-name" value={name} onChange={(e) => setName(e.target.value)} maxLength={120} placeholder={t("namePlaceholder")} />
        </div>
      </div>
      <p className="text-xs text-muted-foreground">{t("treesAuto")}</p>
      <div className="flex justify-end gap-2">
        <Button type="button" variant="ghost" size="sm" onClick={() => onDone(null)}>
          <X /> {t("cancel")}
        </Button>
        <Button type="submit" size="sm" disabled={!code.trim() || create.isPending}>
          {create.isPending ? <Loader2 className="animate-spin" /> : <Save />} {t("create")}
        </Button>
      </div>
    </form>
  );
}
