"""Typed application configuration for OliveShield AI backend."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    """Environment-driven settings with safe Demo Mode defaults."""

    app_name: str = "OliveShield AI Platform API"
    app_version: str = "1.0.0"
    debug: bool = True
    api_prefix: str = "/api"

    # Database: SQLite for demo/local, PostgreSQL URL for production
    database_url: str = f"sqlite:///{(BASE_DIR / 'oliveshield_v2.db').as_posix()}"

    # Security & JWT
    jwt_secret_key: str = "oliveshield-dev-secret-change-in-production"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60 * 24 * 7

    # Upload limits
    max_image_size_mb: int = 10
    allowed_image_extensions: tuple[str, ...] = (".jpg", ".jpeg", ".png", ".webp")

    # AI Vision configuration
    inference_mode: str = "demo"  # demo | cloud_pytorch | edge_onnx
    model_version: str = "oliveshield-vision-demo-v1"
    model_weights_path: str = ""
    confidence_uncertainty_threshold: float = 65.0

    # Environmental Risk configuration
    risk_model_mode: str = "rule_based_baseline"  # rule_based_baseline | sklearn_rf | xgboost
    risk_model_path: str = ""

    # LLM & RAG configuration
    llm_provider: str = "none"  # none | openai | gemini
    llm_api_key: str = ""
    llm_model: str = "gpt-4o-mini"
    llm_base_url: str = "https://api.openai.com/v1"

    # IoT MQTT Bridge configuration
    mqtt_enabled: bool = False
    mqtt_broker_host: str = "localhost"
    mqtt_broker_port: int = 1883
    mqtt_topic_prefix: str = "oliveshield/sensors"

    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    """Return cached settings singleton."""
    return Settings()
