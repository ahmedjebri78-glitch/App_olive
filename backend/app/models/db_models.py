"""SQLAlchemy ORM relational models for all 14 Senya database tables."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(180), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(256), nullable=False)
    preferred_language: Mapped[str] = mapped_column(String(8), default="fr", nullable=False)
    farm_name: Mapped[str] = mapped_column(String(160), default="Mon oliveraie", nullable=False)
    farm_location: Mapped[str] = mapped_column(String(160), default="Kalâa Kebira, Sousse, Tunisia", nullable=False)
    avatar_url: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    is_demo_user: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)

    farms: Mapped[list["Farm"]] = relationship(back_populates="owner", cascade="all, delete-orphan")


class Farm(Base):
    __tablename__ = "farms"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    owner_id: Mapped[Optional[str]] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), index=True, nullable=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    region: Mapped[str] = mapped_column(String(160), nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    area_hectares: Mapped[float] = mapped_column(Float, nullable=False)
    total_trees: Mapped[int] = mapped_column(Integer, nullable=False)
    cultivar: Mapped[str] = mapped_column(String(120), nullable=False)
    health_status: Mapped[str] = mapped_column(String(64), default="Good", nullable=False)
    health_score: Mapped[int] = mapped_column(Integer, default=85, nullable=False)
    boundary_geojson: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    is_simulated: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

    owner: Mapped[Optional["User"]] = relationship(back_populates="farms")
    trees: Mapped[list["OliveTree"]] = relationship(back_populates="farm", cascade="all, delete-orphan")
    stations: Mapped[list["SmartStation"]] = relationship(back_populates="farm", cascade="all, delete-orphan")


class OliveTree(Base):
    __tablename__ = "olive_trees"
    __table_args__ = (Index("ix_olive_trees_farm_code", "farm_id", "tree_code"),)

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    tree_code: Mapped[str] = mapped_column(String(32), index=True, nullable=False)
    farm_id: Mapped[str] = mapped_column(ForeignKey("farms.id", ondelete="CASCADE"), index=True, nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    cultivar: Mapped[str] = mapped_column(String(120), default="Chemlali", nullable=False)
    planting_year: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    health_status: Mapped[str] = mapped_column(String(64), default="Healthy", nullable=False)
    last_inspection_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    latest_diagnosis: Mapped[str] = mapped_column(String(160), default="Healthy - No symptoms", nullable=False)
    notes: Mapped[str] = mapped_column(Text, default="", nullable=False)
    is_simulated: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

    farm: Mapped["Farm"] = relationship(back_populates="trees")


class SmartStation(Base):
    __tablename__ = "smart_stations"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    station_code: Mapped[str] = mapped_column(String(32), unique=True, index=True, nullable=False)
    farm_id: Mapped[str] = mapped_column(ForeignKey("farms.id", ondelete="CASCADE"), index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    zone_name: Mapped[str] = mapped_column(String(120), nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    hardware_type: Mapped[str] = mapped_column(String(120), default="ESP32 + BME280 + Soil/Leaf/Rain/Wind", nullable=False)
    connection_status: Mapped[str] = mapped_column(String(32), default="simulated", nullable=False)
    battery_pct: Mapped[int] = mapped_column(Integer, default=94, nullable=False)
    last_seen_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

    farm: Mapped["Farm"] = relationship(back_populates="stations")


class SensorMeasurement(Base):
    __tablename__ = "sensor_measurements"
    __table_args__ = (Index("ix_sensor_farm_time", "farm_id", "recorded_at"),)

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    station_id: Mapped[str] = mapped_column(ForeignKey("smart_stations.id", ondelete="CASCADE"), index=True, nullable=False)
    farm_id: Mapped[str] = mapped_column(ForeignKey("farms.id", ondelete="CASCADE"), index=True, nullable=False)
    temperature_c: Mapped[float] = mapped_column(Float, nullable=False)
    humidity_pct: Mapped[float] = mapped_column(Float, nullable=False)
    pressure_hpa: Mapped[float] = mapped_column(Float, default=1014.2, nullable=False)
    soil_moisture_pct: Mapped[float] = mapped_column(Float, nullable=False)
    rainfall_mm: Mapped[float] = mapped_column(Float, nullable=False)
    leaf_wetness_pct: Mapped[float] = mapped_column(Float, default=45.0, nullable=False)
    leaf_wetness_hours: Mapped[float] = mapped_column(Float, nullable=False)
    soil_temperature_c: Mapped[float] = mapped_column(Float, nullable=False)
    wind_speed_kmh: Mapped[float] = mapped_column(Float, nullable=False)
    solar_radiation_wm2: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    scenario_name: Mapped[str] = mapped_column(String(64), default="normal", nullable=False)
    is_simulated: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, index=True, nullable=False)


class DroneMission(Base):
    __tablename__ = "drone_missions"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    mission_code: Mapped[str] = mapped_column(String(32), index=True, nullable=False)
    farm_id: Mapped[str] = mapped_column(ForeignKey("farms.id", ondelete="CASCADE"), index=True, nullable=False)
    drone_name: Mapped[str] = mapped_column(String(120), default="Senya UAV-Alpha (Simulated)", nullable=False)
    flight_controller: Mapped[str] = mapped_column(String(120), default="Pixhawk / ArduPilot (MAVLink Ready)", nullable=False)
    companion_computer: Mapped[str] = mapped_column(String(120), default="Raspberry Pi 5 Edge Vision", nullable=False)
    parcel_name: Mapped[str] = mapped_column(String(120), default="North Grove Block A", nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="completed", nullable=False)
    battery_pct: Mapped[int] = mapped_column(Integer, default=82, nullable=False)
    altitude_m: Mapped[float] = mapped_column(Float, default=40.0, nullable=False)
    images_collected: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    trees_analyzed: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    suspicious_trees_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    healthy_canopy_pct: Mapped[float] = mapped_column(Float, default=88.0, nullable=False)
    stressed_canopy_pct: Mapped[float] = mapped_column(Float, default=12.0, nullable=False)
    last_latitude: Mapped[float] = mapped_column(Float, nullable=False)
    last_longitude: Mapped[float] = mapped_column(Float, nullable=False)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    ended_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    is_simulated: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    summary: Mapped[str] = mapped_column(Text, default="", nullable=False)


class DroneImage(Base):
    __tablename__ = "drone_images"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    mission_id: Mapped[str] = mapped_column(ForeignKey("drone_missions.id", ondelete="CASCADE"), index=True, nullable=False)
    farm_id: Mapped[str] = mapped_column(ForeignKey("farms.id", ondelete="CASCADE"), index=True, nullable=False)
    filename: Mapped[str] = mapped_column(String(256), nullable=False)
    capture_timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    drone_latitude: Mapped[float] = mapped_column(Float, nullable=False)
    drone_longitude: Mapped[float] = mapped_column(Float, nullable=False)
    altitude_m: Mapped[float] = mapped_column(Float, default=40.0, nullable=False)
    gimbal_pitch_deg: Mapped[float] = mapped_column(Float, default=-75.0, nullable=False)
    camera_yaw_deg: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    rtk_available: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    estimated_tree_lat: Mapped[float] = mapped_column(Float, nullable=False)
    estimated_tree_lon: Mapped[float] = mapped_column(Float, nullable=False)
    geolocation_precision: Mapped[str] = mapped_column(String(128), default="Approximate (non-RTK gimbal estimate)", nullable=False)
    detected_issue: Mapped[str] = mapped_column(String(120), default="Suspected Foliar Discoloration", nullable=False)
    confidence_percent: Mapped[float] = mapped_column(Float, default=78.5, nullable=False)
    is_suspicious: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    zones_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    is_simulated: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class DiseaseAnalysis(Base):
    __tablename__ = "disease_analyses"
    __table_args__ = (Index("ix_disease_farm_created", "farm_id", "created_at"),)

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    farm_id: Mapped[str] = mapped_column(ForeignKey("farms.id", ondelete="CASCADE"), index=True, nullable=False)
    tree_id: Mapped[Optional[str]] = mapped_column(ForeignKey("olive_trees.id", ondelete="SET NULL"), index=True, nullable=True)
    user_id: Mapped[Optional[str]] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), index=True, nullable=True)
    plant_part: Mapped[str] = mapped_column(String(32), default="leaf", nullable=False)
    image_filename: Mapped[str] = mapped_column(String(256), nullable=False)
    latitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    longitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    farmer_observations: Mapped[str] = mapped_column(Text, default="", nullable=False)
    predicted_class: Mapped[str] = mapped_column(String(120), nullable=False)
    scientific_name: Mapped[str] = mapped_column(String(120), nullable=False)
    confidence_percent: Mapped[float] = mapped_column(Float, nullable=False)
    estimated_severity: Mapped[str] = mapped_column(String(64), default="Not estimated", nullable=False)
    is_uncertain: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_unknown_class: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    affected_regions_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    recommendations_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    env_snapshot_json: Mapped[str] = mapped_column(Text, default="{}", nullable=False)
    model_version: Mapped[str] = mapped_column(String(64), nullable=False)
    inference_mode: Mapped[str] = mapped_column(String(32), default="demo", nullable=False)
    is_demo_mode: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, index=True, nullable=False)

    predictions: Mapped[list["DiseasePrediction"]] = relationship(back_populates="analysis", cascade="all, delete-orphan")


class DiseasePrediction(Base):
    __tablename__ = "disease_predictions"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    analysis_id: Mapped[str] = mapped_column(ForeignKey("disease_analyses.id", ondelete="CASCADE"), index=True, nullable=False)
    class_label: Mapped[str] = mapped_column(String(120), nullable=False)
    probability_percent: Mapped[float] = mapped_column(Float, nullable=False)
    rank: Mapped[int] = mapped_column(Integer, nullable=False)

    analysis: Mapped["DiseaseAnalysis"] = relationship(back_populates="predictions")


class RiskAssessment(Base):
    __tablename__ = "risk_assessments"
    __table_args__ = (Index("ix_risk_farm_created", "farm_id", "created_at"),)

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    farm_id: Mapped[str] = mapped_column(ForeignKey("farms.id", ondelete="CASCADE"), index=True, nullable=False)
    risk_score: Mapped[float] = mapped_column(Float, nullable=False)
    risk_level: Mapped[str] = mapped_column(String(32), nullable=False)
    temperature_c: Mapped[float] = mapped_column(Float, nullable=False)
    humidity_pct: Mapped[float] = mapped_column(Float, nullable=False)
    rainfall_mm_72h: Mapped[float] = mapped_column(Float, nullable=False)
    leaf_wetness_hours: Mapped[float] = mapped_column(Float, nullable=False)
    soil_moisture_pct: Mapped[float] = mapped_column(Float, default=30.0, nullable=False)
    growth_stage: Mapped[str] = mapped_column(String(64), nullable=False)
    primary_diseases_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    contributing_factors_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    forecast_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    recommendations_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    model_mode: Mapped[str] = mapped_column(String(64), default="rule_based_baseline", nullable=False)
    is_demo_mode: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, index=True, nullable=False)


class Alert(Base):
    __tablename__ = "alerts"
    __table_args__ = (Index("ix_alerts_farm_created", "farm_id", "created_at"),)

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    farm_id: Mapped[str] = mapped_column(ForeignKey("farms.id", ondelete="CASCADE"), index=True, nullable=False)
    tree_id: Mapped[Optional[str]] = mapped_column(ForeignKey("olive_trees.id", ondelete="SET NULL"), nullable=True)
    station_id: Mapped[Optional[str]] = mapped_column(ForeignKey("smart_stations.id", ondelete="SET NULL"), nullable=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str] = mapped_column(String(64), nullable=False)
    severity: Mapped[str] = mapped_column(String(32), nullable=False)
    latitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    longitude: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    recommended_action: Mapped[str] = mapped_column(Text, nullable=False)
    is_read: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_simulated: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, index=True, nullable=False)


class ChatbotConversation(Base):
    __tablename__ = "chatbot_conversations"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[Optional[str]] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), index=True, nullable=True)
    farm_id: Mapped[str] = mapped_column(ForeignKey("farms.id", ondelete="CASCADE"), index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(200), default="Senya Agronomy Session", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)

    messages: Mapped[list["ChatbotMessage"]] = relationship(back_populates="conversation", cascade="all, delete-orphan")


class ChatbotMessage(Base):
    __tablename__ = "chatbot_messages"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    conversation_id: Mapped[str] = mapped_column(ForeignKey("chatbot_conversations.id", ondelete="CASCADE"), index=True, nullable=False)
    role: Mapped[str] = mapped_column(String(24), nullable=False)  # user | assistant
    content: Mapped[str] = mapped_column(Text, nullable=False)
    language: Mapped[str] = mapped_column(String(8), default="fr", nullable=False)
    rag_sources_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    context_snapshot_json: Mapped[str] = mapped_column(Text, default="{}", nullable=False)
    is_demo_mode: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, index=True, nullable=False)

    conversation: Mapped["ChatbotConversation"] = relationship(back_populates="messages")


class AgriculturalKnowledgeDocument(Base):
    __tablename__ = "agricultural_knowledge_documents"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    doc_key: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    scientific_name: Mapped[str] = mapped_column(String(160), default="", nullable=False)
    source: Mapped[str] = mapped_column(String(200), nullable=False)
    publication_date: Mapped[str] = mapped_column(String(32), default="2024", nullable=False)
    disease_category: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    reference_url: Mapped[str] = mapped_column(String(512), default="", nullable=False)
    content_json: Mapped[str] = mapped_column(Text, nullable=False)
    keywords_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


class PcbNode(Base):
    """Low-cost soil PCB placed between 4 olive trees.

    Sensors: capacitive soil moisture (PA0), soil EC electrodes (PB4 drive / PA4 sense),
    DS18B20 soil temperature (PB0, 1-Wire), SHT40 air temperature + humidity (I2C PB6/PB7).
    """

    __tablename__ = "pcb_nodes"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    node_code: Mapped[str] = mapped_column(String(32), unique=True, index=True, nullable=False)
    farm_id: Mapped[str] = mapped_column(ForeignKey("farms.id", ondelete="CASCADE"), index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    tree_ids_json: Mapped[str] = mapped_column(Text, default="[]", nullable=False)  # the 4 surrounding trees
    # Calibration of the capacitive soil sensor (12-bit ADC): value in dry air and in water.
    soil_dry_adc: Mapped[int] = mapped_column(Integer, default=3000, nullable=False)
    soil_wet_adc: Mapped[int] = mapped_column(Integer, default=1300, nullable=False)
    # EC calibration: mS/cm (= dS/m) read when the sense ADC is at 4095 (linear, from a reference solution).
    ec_full_scale_ms: Mapped[float] = mapped_column(Float, default=8.0, nullable=False)
    status: Mapped[str] = mapped_column(String(16), default="unknown", nullable=False)  # ok|warning|critical|offline|unknown
    last_seen_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


class PcbReading(Base):
    __tablename__ = "pcb_readings"
    __table_args__ = (Index("ix_pcb_node_time", "node_id", "recorded_at"),)

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    node_id: Mapped[str] = mapped_column(ForeignKey("pcb_nodes.id", ondelete="CASCADE"), index=True, nullable=False)
    farm_id: Mapped[str] = mapped_column(ForeignKey("farms.id", ondelete="CASCADE"), index=True, nullable=False)
    soil_moisture_adc: Mapped[int] = mapped_column(Integer, nullable=False)
    soil_moisture_pct: Mapped[float] = mapped_column(Float, nullable=False)
    soil_temperature_c: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    ec_adc: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    ec_ms_cm: Mapped[Optional[float]] = mapped_column(Float, nullable=True)  # raw EC
    ec25_ms_cm: Mapped[Optional[float]] = mapped_column(Float, nullable=True)  # EC corrected to 25 °C
    air_temperature_c: Mapped[Optional[float]] = mapped_column(Float, nullable=True)  # SHT40
    air_humidity_pct: Mapped[Optional[float]] = mapped_column(Float, nullable=True)  # SHT40
    is_simulated: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, index=True, nullable=False)


class HarvestRecord(Base):
    """What one tree gave at harvest: olives (kg) and oil (litres)."""

    __tablename__ = "harvest_records"
    __table_args__ = (Index("ix_harvest_farm_season", "farm_id", "season"),)

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    farm_id: Mapped[str] = mapped_column(ForeignKey("farms.id", ondelete="CASCADE"), index=True, nullable=False)
    tree_id: Mapped[str] = mapped_column(ForeignKey("olive_trees.id", ondelete="CASCADE"), index=True, nullable=False)
    season: Mapped[int] = mapped_column(Integer, nullable=False)  # harvest year
    harvest_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    olives_kg: Mapped[float] = mapped_column(Float, nullable=False)
    oil_liters: Mapped[float] = mapped_column(Float, nullable=False)
    notes: Mapped[str] = mapped_column(Text, default="", nullable=False)
    is_simulated: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
