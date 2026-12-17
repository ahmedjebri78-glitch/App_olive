"""Senya FastAPI application entrypoint (`backend/app/main.py`)."""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import alerts, auth, chatbot, disease, farms, harvest, history, nodes, risk, trees, voice, weather
from app.config import get_settings
from app.database import SessionLocal, init_db
from app.database.seed import seed_database
from app.services.mqtt_bridge import MqttSensorBridge

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
# httpx logs full URLs at INFO, which would print query-string API keys (OpenWeatherMap appid).
logging.getLogger("httpx").setLevel(logging.WARNING)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    with SessionLocal() as db:
        seed_database(db)
    mqtt_bridge = MqttSensorBridge()
    mqtt_bridge.start()
    yield
    mqtt_bridge.stop()


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description=(
            "Senya — Intelligent Olive Farm Monitoring & Disease Management Platform. "
            "Includes JWT Auth, SQLAlchemy 14-table relational storage, AI Disease Detection (Demo & PyTorch/ONNX ready), "
            "RAG Multilingual Chatbot (FR/AR/EN), low-cost soil PCB nodes (one between 4 trees), "
            "OpenWeatherMap weather and Environmental Disease Risk Estimation."
        ),
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    for router in (
        auth.router,
        farms.router,
        trees.router,
        disease.router,
        nodes.router,
        harvest.router,
        risk.router,
        chatbot.router,
        alerts.router,
        history.router,
        weather.router,
        voice.router,
    ):
        app.include_router(router, prefix=settings.api_prefix)

    @app.get("/health", tags=["System"])
    def health_check() -> dict:
        return {
            "status": "ok",
            "service": settings.app_name,
            "version": settings.app_version,
            "inference_mode": settings.inference_mode,
            "llm_provider": settings.llm_provider,
            "weather_configured": bool(settings.openweather_api_key),
            "voice_configured": bool(settings.tapra_api_key),
            "risk_model_mode": settings.risk_model_mode,
            "docs": "/docs",
        }

    return app


app = create_app()
