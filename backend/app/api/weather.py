"""Live weather at the farm (OpenWeatherMap) and weather-driven disease risk."""

from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.api_schemas import WeatherResponse
from app.services.weather_service import WeatherService

router = APIRouter(prefix="/weather", tags=["Weather & Disease Risk"])


@router.get("", response_model=WeatherResponse, summary="Current weather, 5-day forecast and disease risk at the farm GPS position")
def get_weather(
    farm_id: str = Query(default="farm-sfax-01"),
    lang: Literal["fr", "ar", "en"] = Query(default="fr"),
    db: Session = Depends(get_db),
) -> WeatherResponse:
    return WeatherService().get_weather(db, farm_id, lang)
