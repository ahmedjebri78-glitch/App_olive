"""Pydantic v2 request and response schemas for Senya API."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal, Optional
from pydantic import BaseModel, Field


PlantPart = Literal["leaf", "fruit", "branch", "other"]
RiskLevel = Literal["Low", "Moderate", "High", "Very High"]
GrowthStage = Literal[
    "dormancy",
    "budbreak",
    "flowering",
    "fruit_set",
    "pit_hardening",
    "veraison",
    "harvest",
]
SensorScenario = Literal[
    "normal",
    "high_humidity",
    "rainy",
    "low_soil_moisture",
    "high_temperature",
    "long_leaf_wetness",
]


# ---------------------------------------------------------------------------
# Auth & User Profile
# ---------------------------------------------------------------------------

class UserRegisterRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=120)
    email: str = Field(..., min_length=4, max_length=180)
    password: str = Field(..., min_length=6, max_length=128)
    preferred_language: Literal["fr", "ar", "en"] = "fr"
    farm_name: str = Field(default="Mon oliveraie", max_length=160)
    farm_location: str = Field(default="Kalâa Kebira, Sousse, Tunisia", max_length=160)


class UserLoginRequest(BaseModel):
    email: str
    password: str


class UserProfileResponse(BaseModel):
    id: str
    full_name: str
    email: str
    preferred_language: Literal["fr", "ar", "en"]
    farm_name: str
    farm_location: str
    avatar_url: Optional[str] = None
    is_demo_user: bool = False
    created_at: datetime


class AuthTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserProfileResponse


class UserProfileUpdateRequest(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=120)
    preferred_language: Optional[Literal["fr", "ar", "en"]] = None
    farm_name: Optional[str] = Field(default=None, max_length=160)
    farm_location: Optional[str] = Field(default=None, max_length=160)


# ---------------------------------------------------------------------------
# Farms & Olive Trees
# ---------------------------------------------------------------------------

class SmartStationSummary(BaseModel):
    station_id: str
    station_code: str
    name: str
    zone_name: str
    latitude: float
    longitude: float
    hardware_type: str
    connection_status: Literal["simulated", "online", "offline"]
    battery_pct: int
    last_seen_at: datetime
    latest_soil_moisture_pct: float


class OliveTreeSummary(BaseModel):
    id: str
    tree_code: str
    farm_id: str
    latitude: float
    longitude: float
    cultivar: str
    planting_year: Optional[int] = None
    health_status: Literal["Healthy", "Needs Inspection", "Suspected Disease"]
    last_inspection_at: Optional[datetime] = None
    latest_diagnosis: str
    notes: str
    is_simulated: bool = True


class OliveTreeCreateRequest(BaseModel):
    tree_code: Optional[str] = Field(default=None, max_length=32)
    farm_id: str
    latitude: float = Field(..., ge=-90.0, le=90.0)
    longitude: float = Field(..., ge=-180.0, le=180.0)
    cultivar: str = Field(default="Chemlali", max_length=120)
    planting_year: Optional[int] = Field(default=2015, ge=1900, le=2026)
    health_status: Literal["Healthy", "Needs Inspection", "Suspected Disease"] = "Healthy"
    notes: str = ""
    is_simulated: bool = False


class OliveTreeNoteRequest(BaseModel):
    note: str = Field(..., min_length=1, max_length=2000)
    health_status: Optional[Literal["Healthy", "Needs Inspection", "Suspected Disease"]] = None


class OliveTreeDetailResponse(BaseModel):
    tree: OliveTreeSummary
    farm_name: str
    analyses: list[dict[str, Any]]
    environmental_context: dict[str, Any]
    monitoring_history: list[dict[str, Any]]


class FarmSummary(BaseModel):
    farm_id: str
    name: str
    region: str
    latitude: float
    longitude: float
    area_hectares: float
    total_trees: int
    healthy_trees_count: int
    inspection_trees_count: int
    suspected_disease_trees_count: int
    cultivar: str
    health_status: Literal["Good", "Moderate Attention", "Action Needed"]
    health_score: int = Field(..., ge=0, le=100)
    boundary_polygon: list[list[float]] = Field(default_factory=list)
    stations: list[SmartStationSummary] = Field(default_factory=list)
    is_simulated: bool = True


class FarmMapResponse(BaseModel):
    farm: FarmSummary
    trees: list[OliveTreeSummary]
    stations: list[SmartStationSummary]
    drone_zones: list[dict[str, Any]]
    recent_detections: list[dict[str, Any]]
    is_simulated: bool = True


# ---------------------------------------------------------------------------
# AI Disease Detection
# ---------------------------------------------------------------------------

class AffectedRegion(BaseModel):
    label: str
    x: float = Field(..., ge=0.0, le=1.0)
    y: float = Field(..., ge=0.0, le=1.0)
    width: float = Field(..., gt=0.0, le=1.0)
    height: float = Field(..., gt=0.0, le=1.0)
    intensity: float = Field(..., ge=0.0, le=1.0)


class ClassProbability(BaseModel):
    class_label: str
    probability_percent: float = Field(..., ge=0.0, le=100.0)
    rank: int


class DiseaseAnalysisResponse(BaseModel):
    analysis_id: str
    created_at: datetime
    farm_id: str
    tree_id: Optional[str] = None
    tree_code: Optional[str] = None
    plant_part: PlantPart
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    farmer_observations: str = ""
    predicted_disease: str
    scientific_name: str
    confidence_percent: float = Field(..., ge=0.0, le=100.0)
    estimated_severity: str = "Not estimated"
    confidence_note: str
    uncertainty_warning: Optional[str] = None
    is_uncertain: bool = False
    is_unknown_class: bool = False
    description: str
    symptoms: list[str]
    possible_causes: list[str]
    environmental_factors: list[str]
    preventive_actions: list[str]
    affected_regions: list[AffectedRegion]
    top_predictions: list[ClassProbability] = Field(default_factory=list)
    explainability_available: bool
    model_version: str
    inference_mode: Literal["demo", "cloud_pytorch", "edge_onnx"]
    is_demo_mode: bool
    demo_sample_key: Optional[str] = None
    image_metadata: dict[str, Any] = Field(default_factory=dict)


# ---------------------------------------------------------------------------
# IoT Environmental Monitoring & ESP32 Simulator
# ---------------------------------------------------------------------------

class SensorMeasurementPayload(BaseModel):
    """Matches ESP32 JSON payload from specification."""

    station_id: str = Field(..., examples=["ST01"])
    farm_id: str = Field(default="farm-sfax-01")
    temperature: float = Field(..., ge=-20.0, le=65.0)
    humidity: float = Field(..., ge=0.0, le=100.0)
    pressure_hpa: float = Field(default=1014.2, ge=850.0, le=1085.0)
    soil_moisture: float = Field(..., ge=0.0, le=100.0)
    rainfall: float = Field(..., ge=0.0, le=500.0)
    leaf_wetness: float = Field(..., ge=0.0, le=100.0, description="Leaf surface wetness % (0-100)")
    leaf_wetness_hours: Optional[float] = Field(default=None, ge=0.0, le=24.0)
    soil_temperature: float = Field(..., ge=-10.0, le=60.0)
    wind_speed: float = Field(default=8.5, ge=0.0, le=200.0)
    solar_radiation_wm2: Optional[float] = Field(default=None, ge=0.0, le=1500.0)
    timestamp: Optional[datetime] = None


class SensorReadingOut(BaseModel):
    id: str
    station_id: str
    station_code: str
    zone_name: str
    farm_id: str
    timestamp: datetime
    connection_status: Literal["simulated", "online", "offline"]
    temperature_c: float
    humidity_pct: float
    pressure_hpa: float
    soil_moisture_pct: float
    rainfall_mm: float
    leaf_wetness_pct: float
    leaf_wetness_hours: float
    soil_temperature_c: float
    wind_speed_kmh: float
    solar_radiation_wm2: Optional[float] = None
    scenario_name: str
    is_simulated: bool
    abnormal_flags: list[str] = Field(default_factory=list)
    missing_sensors: list[str] = Field(default_factory=list)


class SensorHistorySeries(BaseModel):
    farm_id: str
    range: Literal["daily", "weekly"]
    is_simulated: bool
    points: list[dict[str, Any]]
    missing_intervals_count: int = 0


class SensorLatestResponse(BaseModel):
    farm_id: str
    latest: SensorReadingOut
    stations: list[SmartStationSummary]
    readings_by_station: list[SensorReadingOut]
    active_scenario: str
    is_simulated: bool
    protocols_ready: list[str]


class SensorSimulateRequest(BaseModel):
    farm_id: str = "farm-sfax-01"
    scenario: SensorScenario = "normal"


# ---------------------------------------------------------------------------
# Drone Monitoring
# ---------------------------------------------------------------------------

class DroneMissionCreateRequest(BaseModel):
    farm_id: str = "farm-sfax-01"
    parcel_name: str = "North Grove Block A"
    altitude_m: float = Field(default=40.0, ge=10.0, le=120.0)
    drone_name: str = "Senya UAV-Alpha (Simulated)"


class DroneMissionOut(BaseModel):
    id: str
    mission_code: str
    farm_id: str
    drone_name: str
    flight_controller: str
    companion_computer: str
    parcel_name: str
    status: str
    battery_pct: int
    altitude_m: float
    images_collected: int
    trees_analyzed: int
    suspicious_trees_count: int
    healthy_canopy_pct: float
    stressed_canopy_pct: float
    last_latitude: float
    last_longitude: float
    started_at: datetime
    ended_at: Optional[datetime] = None
    is_simulated: bool
    summary: str


class DroneImageAnalyzeOut(BaseModel):
    id: str
    mission_id: str
    farm_id: str
    filename: str
    capture_timestamp: datetime
    drone_latitude: float
    drone_longitude: float
    altitude_m: float
    gimbal_pitch_deg: float
    camera_yaw_deg: float
    rtk_available: bool
    estimated_tree_lat: float
    estimated_tree_lon: float
    geolocation_precision: str
    detected_issue: str
    confidence_percent: float
    is_suspicious: bool
    zones: list[dict[str, Any]]
    recommendations: list[str]
    is_simulated: bool


class DroneDashboardResponse(BaseModel):
    farm_id: str
    drone_name: str
    connection_status: str
    battery_pct: int
    last_inspection: Optional[datetime] = None
    total_images_collected: int
    total_suspicious_trees: int
    mission_status: str
    last_latitude: float
    last_longitude: float
    architecture_note: str
    mavlink_ready: bool
    is_simulated: bool
    missions: list[DroneMissionOut]
    recent_images: list[DroneImageAnalyzeOut]


# ---------------------------------------------------------------------------
# Disease Risk Estimation
# ---------------------------------------------------------------------------

class RiskAssessmentRequest(BaseModel):
    farm_id: str = "farm-sfax-01"
    temperature_c: float = Field(default=18.5, ge=-10.0, le=55.0)
    humidity_pct: float = Field(default=81.0, ge=0.0, le=100.0)
    rainfall_mm_72h: float = Field(default=14.2, ge=0.0, le=400.0)
    leaf_wetness_hours: float = Field(default=9.5, ge=0.0, le=24.0)
    soil_moisture_pct: float = Field(default=30.0, ge=0.0, le=100.0)
    growth_stage: GrowthStage = "flowering"
    observed_diseases: list[str] = Field(default_factory=list)


class RiskFactorContribution(BaseModel):
    factor_name: str
    current_value: str
    contribution_score: float = Field(..., ge=0.0, le=100.0)
    impact_level: Literal["Low", "Moderate", "High"]
    explanation: str


class RiskForecastPoint(BaseModel):
    day_label: str
    risk_score: float = Field(..., ge=0.0, le=100.0)
    risk_level: RiskLevel
    expected_humidity_pct: float
    expected_temp_c: float


class RiskAssessmentResponse(BaseModel):
    assessment_id: str
    created_at: datetime
    farm_id: str
    risk_score: float = Field(..., ge=0.0, le=100.0)
    risk_level: RiskLevel
    disease_categories_at_risk: list[str]
    contributing_factors: list[RiskFactorContribution]
    short_term_forecast: list[RiskForecastPoint]
    recommended_monitoring_actions: list[str]
    scientific_disclaimer: str
    model_mode: str
    is_demo_mode: bool


# ---------------------------------------------------------------------------
# Chatbot & RAG
# ---------------------------------------------------------------------------

class RagSourceOut(BaseModel):
    doc_key: str
    title: str
    source: str
    publication_date: str
    disease_category: str
    reference_url: str
    relevance_score: float


class ChatMessageRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    farm_id: str = "farm-sfax-01"
    conversation_id: Optional[str] = None
    preferred_language: Literal["auto", "fr", "ar", "en"] = "auto"
    include_farm_context: bool = True
    # "voice": short spoken answer in Tunisian Darija (Arabic script), no markdown — used by the voice assistant.
    response_style: Literal["chat", "voice"] = "chat"
    # When set, the assistant explains this scan (what was found, where on the photo, what to do).
    analysis_id: Optional[str] = None


class ScanExplainRequest(BaseModel):
    analysis_id: str
    language: Literal["fr", "ar", "en"] = "fr"


class ScanExplainResponse(BaseModel):
    analysis_id: str
    explanation: str
    language: Literal["fr", "ar", "en"]
    is_demo_mode: bool


class ChatMessageOut(BaseModel):
    id: str
    role: Literal["user", "assistant"]
    content: str
    language: Literal["fr", "ar", "en"]
    rag_sources: list[RagSourceOut] = Field(default_factory=list)
    is_demo_mode: bool = True
    created_at: datetime


class ChatMessageResponse(BaseModel):
    conversation_id: str
    reply: str
    detected_language: Literal["fr", "ar", "en"]
    is_demo_mode: bool
    llm_provider: str
    rag_sources: list[RagSourceOut]
    context_used: dict[str, str]
    safety_note: str
    created_at: datetime


class ChatHistoryResponse(BaseModel):
    conversation_id: str
    farm_id: str
    messages: list[ChatMessageOut]


# ---------------------------------------------------------------------------
# Alerts, History, Dashboard, Reports
# ---------------------------------------------------------------------------

class AlertOut(BaseModel):
    alert_id: str
    farm_id: str
    tree_id: Optional[str] = None
    station_id: Optional[str] = None
    title: str
    description: str
    category: str
    severity: Literal["Info", "Warning", "High", "Critical"]
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    recommended_action: str
    is_read: bool
    is_simulated: bool
    created_at: datetime


class HistoryRecordOut(BaseModel):
    record_id: str
    record_type: Literal["leaf_scan", "drone_analysis", "risk_prediction", "sensor_alert", "tree_observation"]
    farm_id: str
    tree_id: Optional[str] = None
    tree_code: Optional[str] = None
    title: str
    subtitle: str
    status_badge: str
    confidence_percent: Optional[float] = None
    estimated_severity: Optional[str] = None
    disease_name: Optional[str] = None
    is_simulated: bool = True
    created_at: datetime
    details: dict[str, Any] = Field(default_factory=dict)


class DashboardOverviewResponse(BaseModel):
    farm: FarmSummary
    latest_sensors: SensorReadingOut
    risk_overview: RiskAssessmentResponse
    recent_activity: list[HistoryRecordOut]
    recent_alerts: list[AlertOut]
    unread_alerts_count: int
    is_demo_mode: bool
    is_simulated_sensors: bool


class FarmReportResponse(BaseModel):
    generated_at: datetime
    farm: FarmSummary
    trees_analyzed_count: int
    suspected_diseases_summary: list[dict[str, Any]]
    latest_environmental_conditions: SensorReadingOut
    latest_risk_assessment: RiskAssessmentResponse
    drone_inspections_summary: list[DroneMissionOut]
    recent_alerts: list[AlertOut]
    data_provenance_note: str
    markdown_report: str


# ---------------------------------------------------------------------------
# Weather (OpenWeatherMap) & weather-driven disease risk
# ---------------------------------------------------------------------------

class WeatherLocation(BaseModel):
    name: str
    country: str = ""
    latitude: float
    longitude: float
    farm_name: str
    source: Literal["farm_gps"] = "farm_gps"


class WeatherCurrent(BaseModel):
    observed_at: datetime
    description: str
    icon: str
    temperature_c: float
    feels_like_c: float
    temp_min_c: float
    temp_max_c: float
    humidity_pct: float
    pressure_hpa: float
    dew_point_c: float
    wind_speed_kmh: float
    wind_gust_kmh: Optional[float] = None
    wind_direction_deg: Optional[float] = None
    clouds_pct: float
    visibility_m: Optional[float] = None
    rain_1h_mm: float = 0.0
    sunrise: Optional[datetime] = None
    sunset: Optional[datetime] = None


class WeatherHourPoint(BaseModel):
    time: datetime
    label: str
    temperature_c: float
    humidity_pct: float
    rain_mm: float
    wind_speed_kmh: float
    rain_probability_pct: float
    description: str
    icon: str


class WeatherDay(BaseModel):
    date: str
    temp_min_c: float
    temp_max_c: float
    humidity_avg_pct: float
    rain_mm: float
    wind_max_kmh: float
    rain_probability_pct: float
    description: str
    icon: str


class WeatherRiskInputs(BaseModel):
    temperature_c: float
    humidity_pct: float
    rainfall_mm_72h: float
    leaf_wetness_hours: float
    soil_moisture_pct: float
    soil_moisture_source: Literal["farm_sensor", "default"]
    growth_stage: GrowthStage


class WeatherResponse(BaseModel):
    farm_id: str
    provider: Literal["openweathermap"] = "openweathermap"
    fetched_at: datetime
    location: WeatherLocation
    current: WeatherCurrent
    next_hours: list[WeatherHourPoint]
    daily: list[WeatherDay]
    risk_inputs: WeatherRiskInputs
    risk: RiskAssessmentResponse
    is_simulated: bool = False


# ---------------------------------------------------------------------------
# Voice assistant (Tapra STT/TTS + chatbot)
# ---------------------------------------------------------------------------

class VoiceSpeakRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=5000)
    voice: Optional[str] = None


class VoiceTurnResponse(BaseModel):
    transcript: str
    reply: str
    conversation_id: str
    audio_base64: Optional[str] = None
    audio_mime: str = "audio/mpeg"
    voice: str
    is_demo_mode: bool
    llm_provider: str
    rag_sources: list[RagSourceOut] = Field(default_factory=list)
    tts_error: Optional[str] = None


class FarmBoundaryUpdate(BaseModel):
    """Farm zone / drone geofence as [[lat, lng], ...] (3 to 100 points, not closed)."""

    polygon: list[list[float]] = Field(..., min_length=3, max_length=100)


# ---------------------------------------------------------------------------
# Low-cost soil PCB nodes (one node between 4 trees)
# ---------------------------------------------------------------------------
NodeStatus = Literal["ok", "warning", "critical", "offline", "unknown"]


class NodeProblem(BaseModel):
    code: str  # dry_soil, waterlogged, root_heat, cold_soil, high_salinity, fungal_local, fungal_weather, heat_wave, frost, offline
    severity: Literal["warning", "critical"]
    value: Optional[float] = None
    message: str  # English text (also used by the AI assistant); the web translates `code`


class PcbNodeCreate(BaseModel):
    farm_id: str = "farm-sfax-01"
    node_code: str = Field(..., min_length=1, max_length=32)
    name: str = Field(default="", max_length=120)
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    soil_dry_adc: int = Field(default=3000, ge=0, le=4095)
    soil_wet_adc: int = Field(default=1300, ge=0, le=4095)
    ec_full_scale_ms: float = Field(default=8.0, gt=0, le=100)


class PcbNodeUpdate(BaseModel):
    name: Optional[str] = Field(default=None, max_length=120)
    latitude: Optional[float] = Field(default=None, ge=-90, le=90)
    longitude: Optional[float] = Field(default=None, ge=-180, le=180)
    soil_dry_adc: Optional[int] = Field(default=None, ge=0, le=4095)
    soil_wet_adc: Optional[int] = Field(default=None, ge=0, le=4095)
    ec_full_scale_ms: Optional[float] = Field(default=None, gt=0, le=100)


class PcbReadingPayload(BaseModel):
    """What the PCB (or its LoRa gateway) sends. Raw ADC values; the server converts and corrects them."""

    node_code: str
    soil_moisture_adc: int = Field(..., ge=0, le=4095, description="PA0 capacitive soil moisture, 0-4095")
    ec_adc: Optional[int] = Field(default=None, ge=0, le=4095, description="PA4 EC sense (PB4 drive), 0-4095")
    soil_temperature_c: Optional[float] = Field(default=None, ge=-55, le=125, description="PB0 DS18B20, degrees C")
    air_temperature_c: Optional[float] = Field(default=None, ge=-40, le=125, description="SHT40 on I2C PB6/PB7, degrees C")
    air_humidity_pct: Optional[float] = Field(default=None, ge=0, le=100, description="SHT40 relative humidity, %")
    timestamp: Optional[datetime] = None


class PcbReadingOut(BaseModel):
    recorded_at: datetime
    soil_moisture_adc: int
    soil_moisture_pct: float
    soil_temperature_c: Optional[float] = None
    ec_adc: Optional[int] = None
    ec_ms_cm: Optional[float] = None
    ec25_ms_cm: Optional[float] = None
    air_temperature_c: Optional[float] = None
    air_humidity_pct: Optional[float] = None
    is_simulated: bool


class NodeTreeRef(BaseModel):
    id: str
    tree_code: str
    latitude: float
    longitude: float


class PcbNodeOut(BaseModel):
    id: str
    node_code: str
    farm_id: str
    name: str
    latitude: float
    longitude: float
    trees: list[NodeTreeRef]
    soil_dry_adc: int
    soil_wet_adc: int
    ec_full_scale_ms: float
    status: NodeStatus
    problems: list[NodeProblem]
    latest: Optional[PcbReadingOut] = None
    last_seen_at: Optional[datetime] = None


class NodesWeatherSummary(BaseModel):
    temperature_c: float
    humidity_pct: float
    rain_next_24h_mm: float
    max_temp_next_24h_c: float
    risk_level: RiskLevel
    description: str


class NodesOverview(BaseModel):
    farm_id: str
    nodes: list[PcbNodeOut]
    counts: dict[str, int]
    weather: Optional[NodesWeatherSummary] = None
    weather_error: Optional[str] = None
    is_simulated: bool


class NodeHistory(BaseModel):
    node_id: str
    points: list[PcbReadingOut]


# ---------------------------------------------------------------------------
# Harvest & yield report (which trees give more oil, and why)
# ---------------------------------------------------------------------------
class HarvestEntry(BaseModel):
    tree_id: str
    olives_kg: float = Field(..., ge=0, le=2000)
    oil_liters: float = Field(..., ge=0, le=500)
    notes: str = Field(default="", max_length=500)


class HarvestSaveRequest(BaseModel):
    farm_id: str = "farm-sfax-01"
    season: int = Field(..., ge=2000, le=2100)
    harvest_date: Optional[datetime] = None
    entries: list[HarvestEntry] = Field(..., min_length=1, max_length=2000)


class HarvestRecordOut(BaseModel):
    id: str
    tree_id: str
    tree_code: str
    season: int
    harvest_date: datetime
    olives_kg: float
    oil_liters: float
    oil_yield_pct: Optional[float] = None  # litres of oil per 100 kg of olives
    notes: str
    is_simulated: bool


class SeasonConditions(BaseModel):
    """Averages of the node readings over the growing season (what the trees lived through)."""

    readings: int
    soil_moisture_avg: Optional[float] = None
    dry_days_pct: Optional[float] = None  # share of days with soil moisture < 20 %
    wet_days_pct: Optional[float] = None  # share of days with soil moisture > 85 %
    ec25_avg: Optional[float] = None
    soil_temp_avg: Optional[float] = None
    hot_days: Optional[int] = None  # days with air >= 38 °C (or soil >= 32 °C)
    humid_days: Optional[int] = None  # days with air RH >= 85 % (fungal conditions)
    air_temp_avg: Optional[float] = None
    air_humidity_avg: Optional[float] = None


class ReportReason(BaseModel):
    code: str  # dry_soil, wet_soil, salinity, heat, fungal, disease, low_oil_content, no_data
    message: str
    value: Optional[float] = None
    best_value: Optional[float] = None


class ZoneReport(BaseModel):
    node_id: Optional[str] = None
    node_code: str
    tree_codes: list[str]
    trees_harvested: int
    olives_kg: float
    oil_liters: float
    oil_per_tree_l: float
    oil_yield_pct: Optional[float] = None
    rank: int
    vs_best_pct: float  # oil per tree compared with the best zone (100 = best)
    conditions: SeasonConditions
    disease_scans: int
    reasons: list[ReportReason]


class TreeYield(BaseModel):
    tree_id: str
    tree_code: str
    node_code: Optional[str] = None
    olives_kg: float
    oil_liters: float
    oil_yield_pct: Optional[float] = None
    rank: int


class PlanItem(BaseModel):
    """One thing a weaker tree lacks compared with the best trees, and what to do about it."""

    code: str  # water, drainage, salinity, fungal, disease, harvest_timing, no_sensor, other
    current: Optional[float] = None
    target: Optional[float] = None
    unit: str = ""
    lacking: str  # what is missing (translated)
    action: str  # what to do so this tree catches up (translated)


class TreePlan(BaseModel):
    tree_id: str
    tree_code: str
    node_code: Optional[str] = None
    oil_liters: float
    target_oil_liters: float
    gap_liters: float
    level_pct: float  # this tree compared with the target (100 = as good as the best trees)
    items: list[PlanItem]


class HarvestReport(BaseModel):
    farm_id: str
    farm_name: str
    season: int
    generated_at: datetime
    trees_harvested: int
    total_olives_kg: float
    total_oil_liters: float
    avg_oil_yield_pct: Optional[float] = None
    best_zone: Optional[str] = None
    zones: list[ZoneReport]
    trees: list[TreeYield]
    # Equalising the trees: how uneven the farm is and how much oil is lost against the best trees.
    uniformity_pct: float  # 100 = every tree gives the same oil
    target_oil_per_tree_l: float  # average of the best quarter of trees: the level every tree should reach
    potential_gain_l: float  # extra oil if every weaker tree reached the target
    plans: list[TreePlan]
    summary: str  # written by the AI assistant (or a rule-based fallback)
    summary_is_ai: bool
    is_simulated: bool
    markdown: str  # the full report, ready to download
