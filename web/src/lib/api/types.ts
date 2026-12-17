/** TypeScript mirrors of backend/app/schemas/api_schemas.py. */

export type Language = "fr" | "ar" | "en";
export type HealthStatus = "Healthy" | "Needs Inspection" | "Suspected Disease";
export type RiskLevel = "Low" | "Moderate" | "High" | "Very High";
export type PlantPart = "leaf" | "fruit" | "branch" | "other";
export type ConnectionStatus = "simulated" | "online" | "offline";
export type AlertSeverity = "Info" | "Warning" | "High" | "Critical";

export interface UserProfile {
  id: string;
  full_name: string;
  email: string;
  preferred_language: Language;
  farm_name: string;
  farm_location: string;
  avatar_url?: string | null;
  is_demo_user: boolean;
  created_at: string;
}

export interface AuthTokenResponse {
  access_token: string;
  token_type: string;
  user: UserProfile;
}

export interface RegisterRequest {
  full_name: string;
  email: string;
  password: string;
  preferred_language?: Language;
  farm_name?: string;
  farm_location?: string;
}

export interface ProfileUpdateRequest {
  full_name?: string;
  preferred_language?: Language;
  farm_name?: string;
  farm_location?: string;
}

export interface Station {
  station_id: string;
  station_code: string;
  name: string;
  zone_name: string;
  latitude: number;
  longitude: number;
  hardware_type: string;
  connection_status: ConnectionStatus;
  battery_pct: number;
  last_seen_at: string;
  latest_soil_moisture_pct: number;
}

export interface TreeSummary {
  id: string;
  tree_code: string;
  farm_id: string;
  latitude: number;
  longitude: number;
  cultivar: string;
  planting_year?: number | null;
  health_status: HealthStatus;
  last_inspection_at?: string | null;
  latest_diagnosis: string;
  notes: string;
  is_simulated: boolean;
}

export interface TreeAnalysis {
  analysis_id: string;
  predicted_class: string;
  scientific_name?: string;
  confidence_percent: number;
  estimated_severity?: string | null;
  plant_part: PlantPart;
  image_filename?: string;
  recommendations?: string[];
  is_demo_mode: boolean;
  created_at: string;
  tree_code?: string;
}

export interface TreeDetail {
  tree: TreeSummary;
  farm_name: string;
  analyses: TreeAnalysis[];
  /** Weather API (air temp, humidity, risk) + the soil node linked to this tree. */
  environmental_context: Partial<{
    temperature_c: number;
    humidity_pct: number;
    weather_risk: RiskLevel;
    node_code: string;
    soil_moisture_pct: number;
    soil_temperature_c: number;
    is_simulated: boolean;
  }> &
    Record<string, unknown>;
  monitoring_history: { event: string; date: string; confidence: string; severity: string }[];
}

export interface Farm {
  farm_id: string;
  name: string;
  region: string;
  latitude: number;
  longitude: number;
  area_hectares: number;
  total_trees: number;
  healthy_trees_count: number;
  inspection_trees_count: number;
  suspected_disease_trees_count: number;
  cultivar: string;
  health_status: "Good" | "Moderate Attention" | "Action Needed";
  health_score: number;
  boundary_polygon: number[][];
  stations: Station[];
  is_simulated: boolean;
}

export interface FarmMap {
  farm: Farm;
  trees: TreeSummary[];
  stations: Station[];
  drone_zones: Record<string, unknown>[];
  recent_detections: Record<string, unknown>[];
  is_simulated: boolean;
}

export interface AffectedRegion {
  label: string;
  x: number;
  y: number;
  width: number;
  height: number;
  intensity: number;
}

export interface DiseaseAnalysis {
  analysis_id: string;
  created_at: string;
  farm_id: string;
  tree_id?: string | null;
  tree_code?: string | null;
  plant_part: PlantPart;
  farmer_observations: string;
  predicted_disease: string;
  scientific_name: string;
  confidence_percent: number;
  estimated_severity?: string | null;
  confidence_note: string;
  uncertainty_warning?: string | null;
  is_uncertain: boolean;
  is_unknown_class: boolean;
  description: string;
  symptoms: string[];
  possible_causes: string[];
  environmental_factors: string[];
  preventive_actions: string[];
  affected_regions: AffectedRegion[];
  top_predictions: { class_label: string; probability_percent: number; rank: number }[];
  explainability_available: boolean;
  model_version: string;
  inference_mode: "demo" | "cloud_pytorch" | "edge_onnx";
  is_demo_mode: boolean;
  demo_sample_key?: string | null;
}

export interface SensorReading {
  id: string;
  station_id: string;
  station_code: string;
  zone_name: string;
  farm_id: string;
  timestamp: string;
  connection_status: ConnectionStatus;
  temperature_c: number;
  humidity_pct: number;
  pressure_hpa: number;
  soil_moisture_pct: number;
  rainfall_mm: number;
  leaf_wetness_pct: number;
  leaf_wetness_hours: number;
  soil_temperature_c: number;
  wind_speed_kmh: number;
  solar_radiation_wm2?: number | null;
  scenario_name: string;
  is_simulated: boolean;
  abnormal_flags: string[];
  missing_sensors: string[];
}

export interface SensorLatest {
  farm_id: string;
  latest: SensorReading;
  stations: Station[];
  readings_by_station: SensorReading[];
  active_scenario: string;
  is_simulated: boolean;
  protocols_ready: string[];
}

export type HistoryRange = "daily" | "weekly";

export interface SensorHistoryPoint {
  timestamp: string;
  label: string;
  temperature_c: number;
  humidity_pct: number;
  pressure_hpa: number;
  soil_moisture_pct: number;
  rainfall_mm: number;
  leaf_wetness_pct: number;
  leaf_wetness_hours: number;
  soil_temperature_c: number;
  wind_speed_kmh: number;
  is_simulated: boolean;
}

export interface SensorHistory {
  farm_id: string;
  range: HistoryRange;
  is_simulated: boolean;
  points: SensorHistoryPoint[];
  missing_intervals_count: number;
}

export interface DroneMission {
  id: string;
  mission_code: string;
  farm_id: string;
  drone_name: string;
  flight_controller: string;
  companion_computer: string;
  parcel_name: string;
  status: string;
  battery_pct: number;
  altitude_m: number;
  images_collected: number;
  trees_analyzed: number;
  suspicious_trees_count: number;
  healthy_canopy_pct: number;
  stressed_canopy_pct: number;
  last_latitude: number;
  last_longitude: number;
  started_at: string;
  ended_at?: string | null;
  is_simulated: boolean;
  summary: string;
}

export interface DroneMissionCreate {
  farm_id: string;
  parcel_name: string;
  altitude_m: number;
}

export interface RiskFactor {
  factor_name: string;
  current_value: string;
  contribution_score: number;
  impact_level: "Low" | "Moderate" | "High";
  explanation: string;
}

export interface RiskAssessment {
  assessment_id: string;
  created_at: string;
  farm_id: string;
  risk_score: number;
  risk_level: RiskLevel;
  disease_categories_at_risk: string[];
  contributing_factors: RiskFactor[];
  short_term_forecast: {
    day_label: string;
    risk_score: number;
    risk_level: RiskLevel;
    expected_humidity_pct: number;
    expected_temp_c: number;
  }[];
  recommended_monitoring_actions: string[];
  scientific_disclaimer: string;
  model_mode: string;
  is_demo_mode: boolean;
}

export interface RagSource {
  doc_key: string;
  title: string;
  source: string;
  publication_date: string;
  disease_category: string;
  reference_url: string;
  relevance_score: number;
}

export interface ChatMessageRequest {
  message: string;
  farm_id: string;
  conversation_id?: string | null;
  preferred_language?: "auto" | Language;
  include_farm_context?: boolean;
  /** Ask the assistant about this scan (what was found, where, what to do). */
  analysis_id?: string | null;
}

export interface ScanExplanation {
  analysis_id: string;
  explanation: string;
  language: Language;
  is_demo_mode: boolean;
}

export interface ChatMessageResponse {
  conversation_id: string;
  reply: string;
  detected_language: Language;
  is_demo_mode: boolean;
  llm_provider: string;
  rag_sources: RagSource[];
  context_used: Record<string, string>;
  safety_note: string;
  created_at: string;
}

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  language: Language;
  rag_sources: RagSource[];
  is_demo_mode: boolean;
  created_at: string;
}

export interface ChatHistory {
  conversation_id: string;
  farm_id: string;
  messages: ChatMessage[];
}

export interface Alert {
  alert_id: string;
  farm_id: string;
  tree_id?: string | null;
  station_id?: string | null;
  title: string;
  description: string;
  category: string;
  severity: AlertSeverity;
  recommended_action: string;
  is_read: boolean;
  is_simulated: boolean;
  created_at: string;
}

export type HistoryRecordType =
  | "leaf_scan"
  | "drone_analysis"
  | "risk_prediction"
  | "sensor_alert"
  | "tree_observation";

export interface HistoryRecord {
  record_id: string;
  record_type: HistoryRecordType;
  farm_id: string;
  tree_id?: string | null;
  tree_code?: string | null;
  title: string;
  subtitle: string;
  status_badge: string;
  confidence_percent?: number | null;
  estimated_severity?: string | null;
  disease_name?: string | null;
  is_simulated: boolean;
  created_at: string;
  details: Record<string, unknown>;
}

export interface DashboardOverview {
  farm: Farm;
  latest_sensors: SensorReading;
  risk_overview: RiskAssessment;
  recent_activity: HistoryRecord[];
  recent_alerts: Alert[];
  unread_alerts_count: number;
  is_demo_mode: boolean;
  is_simulated_sensors: boolean;
}

export interface HealthCheck {
  status: string;
  service: string;
  version: string;
  inference_mode: string;
  llm_provider: string;
}

export interface WeatherCurrent {
  observed_at: string;
  description: string;
  icon: string;
  temperature_c: number;
  feels_like_c: number;
  temp_min_c: number;
  temp_max_c: number;
  humidity_pct: number;
  pressure_hpa: number;
  dew_point_c: number;
  wind_speed_kmh: number;
  wind_gust_kmh?: number | null;
  wind_direction_deg?: number | null;
  clouds_pct: number;
  visibility_m?: number | null;
  rain_1h_mm: number;
  sunrise?: string | null;
  sunset?: string | null;
}

export interface WeatherHourPoint {
  time: string;
  label: string;
  temperature_c: number;
  humidity_pct: number;
  rain_mm: number;
  wind_speed_kmh: number;
  rain_probability_pct: number;
  description: string;
  icon: string;
}

export interface WeatherDay {
  date: string;
  temp_min_c: number;
  temp_max_c: number;
  humidity_avg_pct: number;
  rain_mm: number;
  wind_max_kmh: number;
  rain_probability_pct: number;
  description: string;
  icon: string;
}

export interface Weather {
  farm_id: string;
  provider: "openweathermap";
  fetched_at: string;
  location: { name: string; country: string; latitude: number; longitude: number; farm_name: string; source: "farm_gps" };
  current: WeatherCurrent;
  next_hours: WeatherHourPoint[];
  daily: WeatherDay[];
  risk_inputs: {
    temperature_c: number;
    humidity_pct: number;
    rainfall_mm_72h: number;
    leaf_wetness_hours: number;
    soil_moisture_pct: number;
    soil_moisture_source: "farm_sensor" | "default";
    growth_stage: string;
  };
  risk: RiskAssessment;
  is_simulated: boolean;
}

export interface VoiceTurn {
  transcript: string;
  reply: string;
  conversation_id: string;
  audio_base64?: string | null;
  audio_mime: string;
  voice: string;
  is_demo_mode: boolean;
  llm_provider: string;
  rag_sources: RagSource[];
  tts_error?: string | null;
}

export interface VoiceList {
  default: string;
  data: { name: string; gender: string; description: string }[];
}

// ---------------------------------------------------------------------------
// Soil PCB nodes (one node between 4 trees)
// ---------------------------------------------------------------------------
export type NodeStatus = "ok" | "warning" | "critical" | "offline" | "unknown";

export interface NodeProblem {
  code: string;
  severity: "warning" | "critical";
  value?: number | null;
  message: string;
}

export interface PcbReading {
  recorded_at: string;
  soil_moisture_adc: number;
  soil_moisture_pct: number;
  soil_temperature_c?: number | null;
  ec_adc?: number | null;
  /** Salinity in mS/cm (= dS/m), raw and corrected to 25 °C with the soil temperature. */
  ec_ms_cm?: number | null;
  ec25_ms_cm?: number | null;
  /** SHT40 under the trees. */
  air_temperature_c?: number | null;
  air_humidity_pct?: number | null;
  is_simulated: boolean;
}

export interface NodeTree {
  id: string;
  tree_code: string;
  latitude: number;
  longitude: number;
}

export interface PcbNode {
  id: string;
  node_code: string;
  farm_id: string;
  name: string;
  latitude: number;
  longitude: number;
  trees: NodeTree[];
  soil_dry_adc: number;
  soil_wet_adc: number;
  ec_full_scale_ms: number;
  status: NodeStatus;
  problems: NodeProblem[];
  latest?: PcbReading | null;
  last_seen_at?: string | null;
}

export interface NodesWeather {
  temperature_c: number;
  humidity_pct: number;
  rain_next_24h_mm: number;
  max_temp_next_24h_c: number;
  risk_level: RiskLevel;
  description: string;
}

export interface NodesOverview {
  farm_id: string;
  nodes: PcbNode[];
  counts: Record<NodeStatus, number>;
  weather?: NodesWeather | null;
  weather_error?: string | null;
  is_simulated: boolean;
}

export interface PcbNodeCreate {
  farm_id: string;
  node_code: string;
  name?: string;
  latitude: number;
  longitude: number;
}

export interface PcbNodeUpdate {
  name?: string;
  latitude?: number;
  longitude?: number;
  soil_dry_adc?: number;
  soil_wet_adc?: number;
  ec_full_scale_ms?: number;
}

export interface NodeHistory {
  node_id: string;
  points: PcbReading[];
}

// ---------------------------------------------------------------------------
// Harvest & yield report
// ---------------------------------------------------------------------------
export interface HarvestRecord {
  id: string;
  tree_id: string;
  tree_code: string;
  season: number;
  harvest_date: string;
  olives_kg: number;
  oil_liters: number;
  oil_yield_pct?: number | null;
  notes: string;
  is_simulated: boolean;
}

export interface HarvestEntry {
  tree_id: string;
  olives_kg: number;
  oil_liters: number;
  notes?: string;
}

export interface SeasonConditions {
  readings: number;
  soil_moisture_avg?: number | null;
  dry_days_pct?: number | null;
  wet_days_pct?: number | null;
  ec25_avg?: number | null;
  soil_temp_avg?: number | null;
  hot_days?: number | null;
  humid_days?: number | null;
  air_temp_avg?: number | null;
  air_humidity_avg?: number | null;
}

export interface ReportReason {
  code: string;
  message: string;
  value?: number | null;
  best_value?: number | null;
}

export interface ZoneReport {
  node_id?: string | null;
  node_code: string;
  tree_codes: string[];
  trees_harvested: number;
  olives_kg: number;
  oil_liters: number;
  oil_per_tree_l: number;
  oil_yield_pct?: number | null;
  rank: number;
  vs_best_pct: number;
  conditions: SeasonConditions;
  disease_scans: number;
  reasons: ReportReason[];
}

export interface TreeYield {
  tree_id: string;
  tree_code: string;
  node_code?: string | null;
  olives_kg: number;
  oil_liters: number;
  oil_yield_pct?: number | null;
  rank: number;
}

export interface PlanItem {
  code: string;
  current?: number | null;
  target?: number | null;
  unit: string;
  lacking: string;
  action: string;
}

export interface TreePlan {
  tree_id: string;
  tree_code: string;
  node_code?: string | null;
  oil_liters: number;
  target_oil_liters: number;
  gap_liters: number;
  level_pct: number;
  items: PlanItem[];
}

export interface HarvestReport {
  farm_id: string;
  farm_name: string;
  season: number;
  generated_at: string;
  trees_harvested: number;
  total_olives_kg: number;
  total_oil_liters: number;
  avg_oil_yield_pct?: number | null;
  best_zone?: string | null;
  zones: ZoneReport[];
  trees: TreeYield[];
  uniformity_pct: number;
  target_oil_per_tree_l: number;
  potential_gain_l: number;
  plans: TreePlan[];
  summary: string;
  summary_is_ai: boolean;
  is_simulated: boolean;
  markdown: string;
}
