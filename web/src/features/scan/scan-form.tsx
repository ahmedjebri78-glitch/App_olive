"use client";

import { useEffect, useState } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { FlaskConical, Loader2, ScanLine } from "lucide-react";
import { useTranslations } from "next-intl";
import { toast } from "sonner";
import { useErrorMessage } from "@/components/common/error-state";
import { PageHeader } from "@/components/common/page-header";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { NativeSelect } from "@/components/ui/native-select";
import { Textarea } from "@/components/ui/textarea";
import { diseaseApi, farmsApi } from "@/lib/api/endpoints";
import { qk } from "@/lib/api/query-keys";
import type { PlantPart } from "@/lib/api/types";
import { useFarm } from "@/providers/farm-provider";
import { FormError } from "@/features/auth/form-error";
import { ACCEPTED_TYPES, ImagePicker, MAX_BYTES } from "./image-picker";
import { saveResult } from "./result-store";

const parts: PlantPart[] = ["leaf", "fruit", "branch", "other"];
const samples = ["peacock_spot", "anthracnose", "cercosporiosis", "olive_knot", "healthy_leaf"] as const;

export function ScanForm() {
  const t = useTranslations("scan");
  const errorMessage = useErrorMessage();
  const router = useRouter();
  const params = useSearchParams();
  const qc = useQueryClient();
  const { farmId } = useFarm();

  const [file, setFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [treeId, setTreeId] = useState(params.get("tree") ?? "");
  const [plantPart, setPlantPart] = useState<PlantPart>("leaf");
  const [observations, setObservations] = useState("");
  const [validation, setValidation] = useState<string | null>(null);

  // Tree codes for autocomplete; the field stays free text if this fails.
  const map = useQuery({ queryKey: qk.farmMap(farmId), queryFn: () => farmsApi.map(farmId) });

  useEffect(() => {
    if (!file) return setPreviewUrl(null);
    const url = URL.createObjectURL(file);
    setPreviewUrl(url);
    // Not revoked on unmount: the result page reuses this URL for its preview.
  }, [file]);

  const analyze = useMutation({
    mutationFn: (demoSampleKey?: string) =>
      diseaseApi.analyze({
        file: demoSampleKey ? null : file,
        farmId,
        treeId: treeId.trim() || undefined,
        plantPart,
        observations: observations.trim() || undefined,
        demoSampleKey,
      }),
    onSuccess: (res, demoSampleKey) => {
      saveResult(res, demoSampleKey ? undefined : (previewUrl ?? undefined));
      qc.invalidateQueries({ queryKey: ["history"] });
      qc.invalidateQueries({ queryKey: qk.dashboard(farmId) });
      if (res.tree_id) qc.invalidateQueries({ queryKey: qk.tree(res.tree_id) });
      router.push(`/scan/result/${encodeURIComponent(res.analysis_id)}`);
    },
    onError: (e) => toast.error(errorMessage(e)),
  });

  const pick = (f: File) => {
    if (!ACCEPTED_TYPES.includes(f.type)) return setValidation(t("invalidType"));
    if (f.size > MAX_BYTES) return setValidation(t("tooLarge"));
    setValidation(null);
    setFile(f);
  };

  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) return setValidation(t("imageRequired"));
    analyze.mutate(undefined);
  };

  const busy = analyze.isPending;

  return (
    <>
      <PageHeader title={t("title")} description={t("subtitle")} />
      <form onSubmit={submit} className="grid gap-4 lg:grid-cols-5">
        <Card className="lg:col-span-3">
          <CardContent className="space-y-3 pt-5">
            <ImagePicker previewUrl={previewUrl} onPick={pick} onClear={() => setFile(null)} />
            {validation && <FormError message={validation} />}
          </CardContent>
        </Card>

        <div className="space-y-4 lg:col-span-2">
          <Card>
            <CardContent className="space-y-4 pt-5">
              <div className="space-y-2">
                <Label htmlFor="tree">{t("treeId")}</Label>
                <Input
                  id="tree"
                  list="tree-codes"
                  value={treeId}
                  onChange={(e) => setTreeId(e.target.value)}
                  placeholder={t("treeIdPlaceholder")}
                  maxLength={64}
                  dir="ltr"
                />
                <datalist id="tree-codes">
                  {map.data?.trees.map((tr) => <option key={tr.id} value={tr.tree_code} />)}
                </datalist>
                <p className="text-xs text-muted-foreground">{t("treeIdHint")}</p>
              </div>
              <div className="space-y-2">
                <Label htmlFor="part">{t("plantPart")}</Label>
                <NativeSelect id="part" value={plantPart} onChange={(e) => setPlantPart(e.target.value as PlantPart)}>
                  {parts.map((p) => (
                    <option key={p} value={p}>
                      {t(`parts.${p}`)}
                    </option>
                  ))}
                </NativeSelect>
              </div>
              <div className="space-y-2">
                <Label htmlFor="obs">{t("observations")}</Label>
                <Textarea
                  id="obs"
                  value={observations}
                  onChange={(e) => setObservations(e.target.value)}
                  placeholder={t("observationsPlaceholder")}
                  maxLength={2000}
                />
              </div>
              <Button type="submit" size="lg" className="w-full" disabled={busy}>
                {busy && !analyze.variables ? <Loader2 className="animate-spin" /> : <ScanLine />}
                {busy && !analyze.variables ? t("analyzing") : t("analyze")}
              </Button>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-sm">
                <FlaskConical className="size-4 text-warning" /> {t("samplesTitle")}
              </CardTitle>
              <CardDescription>{t("samplesHint")}</CardDescription>
            </CardHeader>
            <CardContent className="flex flex-wrap gap-2">
              {samples.map((key) => (
                <Button
                  key={key}
                  size="sm"
                  variant="soft"
                  className="rounded-full"
                  disabled={busy}
                  onClick={() => analyze.mutate(key)}
                >
                  {busy && analyze.variables === key && <Loader2 className="animate-spin" />}
                  {t(`samples.${key}`)}
                </Button>
              ))}
            </CardContent>
          </Card>
        </div>
      </form>
    </>
  );
}
