"use client";

import { useState } from "react";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { Loader2 } from "lucide-react";
import { useTranslations } from "next-intl";
import { toast } from "sonner";
import { useErrorMessage } from "@/components/common/error-state";
import { useEnumLabel } from "@/components/common/status-badges";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Label } from "@/components/ui/label";
import { NativeSelect } from "@/components/ui/native-select";
import { Textarea } from "@/components/ui/textarea";
import { treesApi } from "@/lib/api/endpoints";
import type { HealthStatus } from "@/lib/api/types";

const statuses: HealthStatus[] = ["Healthy", "Needs Inspection", "Suspected Disease"];

export function AddNoteForm({ treeId }: { treeId: string }) {
  const t = useTranslations("tree");
  const health = useEnumLabel("health");
  const errorMessage = useErrorMessage();
  const qc = useQueryClient();
  const [note, setNote] = useState("");
  const [status, setStatus] = useState<HealthStatus | "">("");

  const save = useMutation({
    mutationFn: () => treesApi.addNote(treeId, note.trim(), status || undefined),
    onSuccess: () => {
      toast.success(t("noteSaved"));
      setNote("");
      setStatus("");
      // Prefix match: the page may be keyed by tree id or by tree code.
      qc.invalidateQueries({ queryKey: ["tree"] });
      qc.invalidateQueries({ queryKey: ["history"] });
      qc.invalidateQueries({ queryKey: ["farm-map"] });
      qc.invalidateQueries({ queryKey: ["dashboard"] });
    },
    onError: (e) => toast.error(errorMessage(e)),
  });

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-sm">{t("addNote")}</CardTitle>
      </CardHeader>
      <CardContent>
        <form
          className="space-y-3"
          onSubmit={(e) => {
            e.preventDefault();
            if (note.trim()) save.mutate();
          }}
        >
          <Textarea
            value={note}
            onChange={(e) => setNote(e.target.value)}
            placeholder={t("notePlaceholder")}
            maxLength={2000}
            required
            aria-label={t("addNote")}
            dir="auto"
          />
          <div className="space-y-2">
            <Label htmlFor="status">{t("statusUpdate")}</Label>
            <NativeSelect id="status" value={status} onChange={(e) => setStatus(e.target.value as HealthStatus | "")}>
              <option value="">{t("keepStatus")}</option>
              {statuses.map((s) => (
                <option key={s} value={s}>
                  {health(s)}
                </option>
              ))}
            </NativeSelect>
          </div>
          <Button type="submit" className="w-full" disabled={!note.trim() || save.isPending}>
            {save.isPending && <Loader2 className="animate-spin" />} {t("saveNote")}
          </Button>
        </form>
      </CardContent>
    </Card>
  );
}
