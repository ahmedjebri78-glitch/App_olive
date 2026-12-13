"""Environmental IoT Sensor endpoints & ESP32 scenario simulator."""

from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.api_schemas import (
    SensorHistorySeries,
    SensorLatestResponse,
    SensorMeasurementPayload,
    SensorReadingOut,
    SensorSimulateRequest,
)
from app.services.sensor_service import SensorService

router = APIRouter(prefix="/sensors", tags=["Environmental IoT Sensors"])


@router.post("/measurements", response_model=SensorReadingOut, summary="Ingest ESP32 ground station telemetry")
def post_sensor_measurement(payload: SensorMeasurementPayload, db: Session = Depends(get_db)) -> SensorReadingOut:
    return SensorService().ingest_measurement(db, payload, is_simulated=False, scenario_name="live_esp32")


@router.get("/latest", response_model=SensorLatestResponse, summary="Get latest sensor measurements and stations")
def get_latest_sensors(farm_id: str = Query(default="farm-sfax-01"), db: Session = Depends(get_db)) -> SensorLatestResponse:
    return SensorService().get_latest(db, farm_id)


@router.get("/history", response_model=SensorHistorySeries, summary="Get daily or weekly historical telemetry")
def get_sensor_history(
    farm_id: str = Query(default="farm-sfax-01"),
    range: Literal["daily", "weekly"] = Query(default="daily"),
    db: Session = Depends(get_db),
) -> SensorHistorySeries:
    return SensorService().get_history(db, farm_id, range_type=range)


@router.post("/simulate", response_model=SensorReadingOut, summary="Trigger a realistic ESP32 environmental scenario")
def simulate_sensor_scenario(payload: SensorSimulateRequest, db: Session = Depends(get_db)) -> SensorReadingOut:
    return SensorService().simulate_scenario(db, payload.farm_id, payload.scenario)
