import { api, apiBlob } from "./client";
import { apiBase } from "./config";
import type * as T from "./types";

export const authApi = {
  login: (email: string, password: string) =>
    api<T.AuthTokenResponse>("/auth/login", { method: "POST", json: { email, password } }),
  register: (payload: T.RegisterRequest) =>
    api<T.AuthTokenResponse>("/auth/register", { method: "POST", json: payload }),
  demoLogin: () => api<T.AuthTokenResponse>("/auth/demo-login", { method: "POST" }),
  me: () => api<T.UserProfile>("/auth/me"),
  updateProfile: (payload: T.ProfileUpdateRequest) =>
    api<T.UserProfile>("/auth/profile", { method: "PATCH", json: payload }),
};

export const farmsApi = {
  list: () => api<T.Farm[]>("/farms"),
  map: (farmId: string) => api<T.FarmMap>("/farms/map", { query: { farm_id: farmId } }),
  updateBoundary: (farmId: string, polygon: [number, number][]) =>
    api<T.Farm>(`/farms/${encodeURIComponent(farmId)}/boundary`, { method: "PUT", json: { polygon } }),
  dashboard: (farmId: string) =>
    api<T.DashboardOverview>("/dashboard/overview", { query: { farm_id: farmId } }),
};

export const farmZoneApi = {
  moveIntoZone: (farmId: string) => api<T.Farm>(`/farms/${encodeURIComponent(farmId)}/move-into-zone`, { method: "POST" }),
};

export const treesApi = {
  detail: (treeId: string) => api<T.TreeDetail>(`/trees/${encodeURIComponent(treeId)}`),
  history: (treeId: string) => api<T.TreeAnalysis[]>(`/trees/${encodeURIComponent(treeId)}/history`),
  addNote: (treeId: string, note: string, health_status?: T.HealthStatus) =>
    api<T.TreeSummary>(`/trees/${encodeURIComponent(treeId)}/notes`, {
      method: "POST",
      json: { note, health_status },
    }),
};

export interface AnalyzeInput {
  file?: File | null;
  farmId: string;
  treeId?: string;
  plantPart: T.PlantPart;
  observations?: string;
  demoSampleKey?: string;
}

export const diseaseApi = {
  analyze: (input: AnalyzeInput) => {
    const form = new FormData();
    if (input.file) form.append("file", input.file);
    form.append("farm_id", input.farmId);
    form.append("plant_part", input.plantPart);
    if (input.treeId) form.append("tree_id", input.treeId);
    if (input.observations) form.append("farmer_observations", input.observations);
    if (input.demoSampleKey) form.append("demo_sample_key", input.demoSampleKey);
    return api<T.DiseaseAnalysis>("/disease/analyze", { method: "POST", form });
  },
};

export const nodesApi = {
  list: (farmId: string) => api<T.NodesOverview>("/nodes", { query: { farm_id: farmId } }),
  create: (payload: T.PcbNodeCreate) => api<T.PcbNode>("/nodes", { method: "POST", json: payload }),
  update: (nodeId: string, payload: T.PcbNodeUpdate) =>
    api<T.PcbNode>(`/nodes/${encodeURIComponent(nodeId)}`, { method: "PUT", json: payload }),
  remove: (nodeId: string) => api<void>(`/nodes/${encodeURIComponent(nodeId)}`, { method: "DELETE" }),
  history: (nodeId: string, hours = 48) =>
    api<T.NodeHistory>(`/nodes/${encodeURIComponent(nodeId)}/history`, { query: { hours } }),
  simulate: (farmId: string) => api<T.NodesOverview>("/nodes/simulate", { method: "POST", query: { farm_id: farmId } }),
};

export const harvestApi = {
  list: (farmId: string, season: number) => api<T.HarvestRecord[]>("/harvest", { query: { farm_id: farmId, season } }),
  seasons: (farmId: string) => api<number[]>("/harvest/seasons", { query: { farm_id: farmId } }),
  save: (farmId: string, season: number, entries: T.HarvestEntry[]) =>
    api<T.HarvestRecord[]>("/harvest", { method: "PUT", json: { farm_id: farmId, season, entries } }),
  remove: (recordId: string) => api<void>(`/harvest/${encodeURIComponent(recordId)}`, { method: "DELETE" }),
  report: (farmId: string, season: number, lang: T.Language) =>
    api<T.HarvestReport>("/harvest/report", { query: { farm_id: farmId, season, lang } }),
};

export const riskApi = {
  assessment: (farmId: string) =>
    api<T.RiskAssessment>("/risk/assessment", { query: { farm_id: farmId } }),
};

export const weatherApi = {
  get: (farmId: string, lang: string) => api<T.Weather>("/weather", { query: { farm_id: farmId, lang } }),
};

export const chatbotApi = {
  send: (payload: T.ChatMessageRequest) =>
    api<T.ChatMessageResponse>("/chatbot/message", { method: "POST", json: payload }),
  explainScan: (analysisId: string, language: T.Language) =>
    api<T.ScanExplanation>("/chatbot/explain-scan", { method: "POST", json: { analysis_id: analysisId, language } }),
  history: (farmId: string) => api<T.ChatHistory>("/chatbot/history", { query: { farm_id: farmId } }),
  clear: (farmId: string) =>
    api<{ status: string }>("/chatbot/history", { method: "DELETE", query: { farm_id: farmId } }),
};

export const voiceApi = {
  voices: () => api<T.VoiceList>("/voice/voices"),
  speak: (text: string, voice?: string) => apiBlob("/voice/speak", { text: text.slice(0, 5000), voice }),
  converse: (audio: Blob, farmId: string, conversationId: string | null, voice: string) => {
    const ext = audio.type.includes("mp4") ? "m4a" : audio.type.includes("ogg") ? "ogg" : "webm";
    const form = new FormData();
    form.append("file", audio, `speech.${ext}`);
    form.append("farm_id", farmId);
    if (conversationId) form.append("conversation_id", conversationId);
    if (voice) form.append("voice", voice);
    return api<T.VoiceTurn>("/voice/converse", { method: "POST", form });
  },
};

export const alertsApi = {
  list: (farmId: string) => api<T.Alert[]>("/alerts", { query: { farm_id: farmId } }),
  markRead: (alertId: string) =>
    api<T.Alert>(`/alerts/${encodeURIComponent(alertId)}/read`, { method: "POST" }),
};

export const historyApi = {
  list: (farmId: string, recordType?: T.HistoryRecordType) =>
    api<T.HistoryRecord[]>("/history", { query: { farm_id: farmId, record_type: recordType } }),
};

/** /health lives outside the /api prefix. */
export async function healthCheck(): Promise<T.HealthCheck> {
  const res = await fetch(`${apiBase()}/health`);
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}
