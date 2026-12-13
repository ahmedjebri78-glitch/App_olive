"""Pydantic v2 request and response schemas for OliveShield AI API."""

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
    farm_name: str = Field(default="Domaine El Zeitoun", max_length=160)
    farm_location: str = Field(default="Sfax, Tunisia", max_length=160)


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
    drone_name: str = "OliveShield UAV-Alpha (Simulated)"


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
