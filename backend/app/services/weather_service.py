"""Live weather from OpenWeatherMap at the farm's GPS position, and disease risk derived from it.

The API key never leaves the server. Responses are cached per farm for WEATHER_CACHE_SECONDS
to stay within the free quota.
"""

from __future__ import annotations

import logging
import math
import time
from collections import defaultdict
from datetime import datetime, timezone
from typing import Any

import httpx
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models.db_models import Farm
from app.schemas.api_schemas import (
    RiskAssessmentRequest,
    WeatherCurrent,
    WeatherDay,
    WeatherHourPoint,
    WeatherLocation,
    WeatherResponse,
    WeatherRiskInputs,
)
from app.services.risk_service import RiskService

logger = logging.getLogger(__name__)

_cache: dict[str, tuple[float, dict[str, Any], dict[str, Any]]] = {}

# Olive phenology in Tunisia / Mediterranean, by month.
GROWTH_STAGE_BY_MONTH = {
    1: "dormancy", 2: "dormancy", 3: "budbreak", 4: "flowering", 5: "flowering", 6: "fruit_set",
    7: "pit_hardening", 8: "pit_hardening", 9: "veraison", 10: "veraison", 11: "harvest", 12: "harvest",
}


def _ts(value: int | None, offset: int = 0) -> datetime | None:
    return datetime.fromtimestamp(value, tz=timezone.utc) if value else None


def _kmh(ms: float | None) -> float | None:
    return round(ms * 3.6, 1) if ms is not None else None


def _dew_point(t: float, rh: float) -> float:
    """Magnus formula."""
    a, b = 17.62, 243.12
    gamma = math.log(max(rh, 1.0) / 100.0) + a * t / (b + t)
    return round(b * gamma / (a - gamma), 1)


class WeatherService:
    def __init__(self) -> None:
        self.settings = get_settings()

    def _fetch(self, lat: float, lon: float, lang: str) -> tuple[dict[str, Any], dict[str, Any]]:
        key = self.settings.openweather_api_key
        if not key:
            raise HTTPException(
                status_code=503,
                detail="OPENWEATHER_API_KEY is not configured on the server (backend/.env).",
            )
        cache_key = f"{lat:.4f},{lon:.4f},{lang}"
        hit = _cache.get(cache_key)
        if hit and time.time() - hit[0] < self.settings.weather_cache_seconds:
            return hit[1], hit[2]

        params = {"lat": lat, "lon": lon, "units": "metric", "lang": lang, "appid": key}
        base = self.settings.openweather_base_url.rstrip("/")
        try:
            with httpx.Client(timeout=15.0) as client:
                cur = client.get(f"{base}/weather", params=params)
                fc = client.get(f"{base}/forecast", params=params)
        except httpx.HTTPError as exc:
            raise HTTPException(status_code=502, detail=f"OpenWeatherMap unreachable: {exc.__class__.__name__}") from exc

        for resp in (cur, fc):
            if resp.status_code == 401:
                raise HTTPException(status_code=502, detail="OpenWeatherMap rejected the API key (401). New keys can take up to 2 hours to activate.")
            if resp.status_code != 200:
                raise HTTPException(status_code=502, detail=f"OpenWeatherMap error {resp.status_code}: {resp.text[:200]}")

        data = (cur.json(), fc.json())
        _cache[cache_key] = (time.time(), *data)
        return data

    def get_weather(self, db: Session, farm_id: str, lang: str = "fr") -> WeatherResponse:
        farm = db.query(Farm).filter(Farm.id == farm_id).first()
        if farm is None:
            raise HTTPException(status_code=404, detail="Farm not found.")

        owm_lang = lang if lang in ("fr", "ar", "en") else "fr"
        cur, fc = self._fetch(farm.latitude, farm.longitude, owm_lang)

        main, wind, weather0 = cur["main"], cur.get("wind", {}), (cur.get("weather") or [{}])[0]
        current = WeatherCurrent(
            observed_at=_ts(cur.get("dt")) or datetime.now(timezone.utc),
            description=weather0.get("description", ""),
            icon=weather0.get("icon", ""),
            temperature_c=main["temp"],
            feels_like_c=main.get("feels_like", main["temp"]),
            temp_min_c=main.get("temp_min", main["temp"]),
            temp_max_c=main.get("temp_max", main["temp"]),
            humidity_pct=main["humidity"],
            pressure_hpa=main.get("pressure", 1013),
            dew_point_c=_dew_point(main["temp"], main["humidity"]),
            wind_speed_kmh=_kmh(wind.get("speed", 0.0)) or 0.0,
            wind_gust_kmh=_kmh(wind.get("gust")),
            wind_direction_deg=wind.get("deg"),
            clouds_pct=cur.get("clouds", {}).get("all", 0),
            visibility_m=cur.get("visibility"),
            rain_1h_mm=cur.get("rain", {}).get("1h", 0.0),
            sunrise=_ts(cur.get("sys", {}).get("sunrise")),
            sunset=_ts(cur.get("sys", {}).get("sunset")),
        )

        tz_offset = fc.get("city", {}).get("timezone", 0)
        slots = fc.get("list", [])
        hours = [
            WeatherHourPoint(
                time=_ts(s["dt"]),
                label=datetime.fromtimestamp(s["dt"] + tz_offset, tz=timezone.utc).strftime("%a %H:%M"),
                temperature_c=s["main"]["temp"],
                humidity_pct=s["main"]["humidity"],
                rain_mm=s.get("rain", {}).get("3h", 0.0),
                wind_speed_kmh=_kmh(s.get("wind", {}).get("speed", 0.0)) or 0.0,
                rain_probability_pct=round(s.get("pop", 0.0) * 100),
                description=(s.get("weather") or [{}])[0].get("description", ""),
                icon=(s.get("weather") or [{}])[0].get("icon", ""),
            )
            for s in slots
        ]

        by_day: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for s in slots:
            day = datetime.fromtimestamp(s["dt"] + tz_offset, tz=timezone.utc).strftime("%Y-%m-%d")
            by_day[day].append(s)
        daily = []
        for day, items in list(by_day.items())[:6]:
            mid = items[len(items) // 2]
            daily.append(
                WeatherDay(
                    date=day,
                    temp_min_c=min(i["main"]["temp_min"] for i in items),
                    temp_max_c=max(i["main"]["temp_max"] for i in items),
                    humidity_avg_pct=round(sum(i["main"]["humidity"] for i in items) / len(items)),
                    rain_mm=round(sum(i.get("rain", {}).get("3h", 0.0) for i in items), 1),
                    wind_max_kmh=max(_kmh(i.get("wind", {}).get("speed", 0.0)) or 0.0 for i in items),
                    rain_probability_pct=round(max(i.get("pop", 0.0) for i in items) * 100),
                    description=(mid.get("weather") or [{}])[0].get("description", ""),
                    icon=(mid.get("weather") or [{}])[0].get("icon", ""),
                )
            )

        # Risk inputs from the next 72 h of forecast (24 three-hour slots).
        next72 = slots[:24]
        rain_72h = current.rain_1h_mm + sum(s.get("rain", {}).get("3h", 0.0) for s in next72)
        # Leaf wetness proxy: hours in the next 24 h with rain or RH >= 90 %.
        wet_hours = sum(3 for s in slots[:8] if s.get("rain", {}).get("3h", 0.0) > 0.1 or s["main"]["humidity"] >= 90)
        from app.services.node_service import NodeService  # local import: node_service imports this module

        node_soil = NodeService.farm_soil_moisture(db, farm_id)  # real PCB readings only
        month = datetime.now(timezone.utc).month
        inputs = WeatherRiskInputs(
            temperature_c=round(current.temperature_c, 1),
            humidity_pct=current.humidity_pct,
            rainfall_mm_72h=round(min(rain_72h, 400.0), 1),
            leaf_wetness_hours=float(min(wet_hours, 24)),
            soil_moisture_pct=node_soil if node_soil is not None else 30.0,
            soil_moisture_source="farm_sensor" if node_soil is not None else "default",
            growth_stage=GROWTH_STAGE_BY_MONTH[month],  # type: ignore[arg-type]
        )
        risk = RiskService().evaluate(
            db,
            RiskAssessmentRequest(
                farm_id=farm_id,
                temperature_c=max(-10.0, min(55.0, inputs.temperature_c)),
                humidity_pct=inputs.humidity_pct,
                rainfall_mm_72h=inputs.rainfall_mm_72h,
                leaf_wetness_hours=inputs.leaf_wetness_hours,
                soil_moisture_pct=inputs.soil_moisture_pct,
                growth_stage=inputs.growth_stage,
            ),
            persist=False,
        )
        # The weather itself is real, so this assessment is not demo data.
        risk = risk.model_copy(update={"is_demo_mode": False})

        return WeatherResponse(
            farm_id=farm_id,
            fetched_at=datetime.now(timezone.utc),
            location=WeatherLocation(
                name=cur.get("name") or fc.get("city", {}).get("name", ""),
                country=cur.get("sys", {}).get("country", ""),
                latitude=farm.latitude,
                longitude=farm.longitude,
                farm_name=farm.name,
            ),
            current=current,
            next_hours=hours[:16],
            daily=daily,
            risk_inputs=inputs,
            risk=risk,
        )
