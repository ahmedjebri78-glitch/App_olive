import type { DiseaseAnalysis } from "@/lib/api/types";

/**
 * The backend has no "get analysis by id" endpoint, so the analyze response is kept
 * client-side: JSON in sessionStorage (survives reload), the preview image in memory.
 */
const KEY = (id: string) => `oliveshield.analysis.${id}`;
const images = new Map<string, string>();
const memory = new Map<string, DiseaseAnalysis>();

export function saveResult(analysis: DiseaseAnalysis, imageUrl?: string) {
  try {
    sessionStorage.setItem(KEY(analysis.analysis_id), JSON.stringify(analysis));
  } catch {
    /* storage full or disabled: the in-memory copy below still works for this visit */
  }
  memory.set(analysis.analysis_id, analysis);
  if (imageUrl) images.set(analysis.analysis_id, imageUrl);
}

export function loadResult(id: string): { analysis: DiseaseAnalysis; imageUrl?: string } | null {
  let analysis = memory.get(id);
  if (!analysis) {
    const raw = sessionStorage.getItem(KEY(id));
    if (raw) analysis = JSON.parse(raw) as DiseaseAnalysis;
  }
  return analysis ? { analysis, imageUrl: images.get(id) } : null;
}
