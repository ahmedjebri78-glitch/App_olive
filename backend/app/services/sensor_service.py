"""IoT environmental sensor ingestion, abnormal detection, and realistic ESP32 scenario simulator."""

from __future__ import annotations

import uuid
from datetime import timedelta

from sqlalchemy.orm import Session

from app.models.db_models import SensorMeasurement, SmartStation, utc_now
from app.schemas.api_schemas import (
    SensorHistorySeries,
    SensorLatestResponse,
    SensorMeasurementPayload,
    SensorReadingOut,
    SensorScenario,
    SmartStationSummary,
)
from app.services.notification_service import NotificationService


SCENARIO_PRESETS: dict[SensorScenario, dict[str, float]] = {
    "normal": {
        "temperature": 21.5,
        "humidity": 61.0,
        "pressure_hpa": 1015.4,
        "soil_moisture": 31.5,
        "rainfall": 0.0,
        "leaf_wetness": 22.0,
        "leaf_wetness_hours": 2.5,
        "soil_temperature": 18.8,
        "wind_speed": 9.2,
        "solar_radiation": 540.0,
    },
    "high_humidity": {
        "temperature": 18.2,
        "humidity": 87.5,
        "pressure_hpa": 1011.8,
        "soil_moisture": 34.0,
        "rainfall": 1.4,
        "leaf_wetness": 78.0,
        "leaf_wetness_hours": 10.5,
        "soil_temperature": 16.4,
        "wind_speed": 4.2,
        "solar_radiation": 210.0,
    },
    "rainy": {
        "temperature": 16.4,
        "humidity": 91.0,
        "pressure_hpa": 1006.5,
        "soil_moisture": 44.5,
        "rainfall": 14.8,
        "leaf_wetness": 92.0,
        "leaf_wetness_hours": 13.0,
        "soil_temperature": 15.1,
        "wind_speed": 15.8,
        "solar_radiation": 110.0,
    },
    "low_soil_moisture": {
        "temperature": 31.2,
        "humidity": 36.0,
        "pressure_hpa": 1016.2,
        "soil_moisture": 15.8,
        "rainfall": 0.0,
        "leaf_wetness": 6.0,
        "leaf_wetness_hours": 0.5,
        "soil_temperature": 26.4,
        "wind_speed": 13.5,
        "solar_radiation": 790.0,
    },
    "high_temperature": {
        "temperature": 39.4,
        "humidity": 26.0,
        "pressure_hpa": 1013.1,
        "soil_moisture": 19.5,
        "rainfall": 0.0,
        "leaf_wetness": 2.0,
        "leaf_wetness_hours": 0.0,
        "soil_temperature": 30.2,
        "wind_speed": 18.4,
        "solar_radiation": 880.0,
    },
    "long_leaf_wetness": {
        "temperature": 15.8,
        "humidity": 89.0,
        "pressure_hpa": 1012.0,
        "soil_moisture": 35.0,
        "rainfall": 2.2,
        "leaf_wetness": 88.0,
        "leaf_wetness_hours": 14.5,
        "soil_temperature": 14.9,
        "wind_speed": 2.8,
        "solar_radiation": 160.0,
    },
}


class SensorService:
    """Manages ESP32 sensor telemetry, scenario simulation, and historical charts."""

    def __init__(self) -> None:
        self.notifier = NotificationService()

    @staticmethod
    def _abnormal_flags(m: SensorMeasurement) -> list[str]:
        flags: list[str] = []
        if m.soil_moisture_pct < 20.0:
            flags.append("Low Soil Moisture (<20%)")
        if m.temperature_c >= 36.0:
            flags.append("High Air Temperature (>=36°C)")
        if m.humidity_pct >= 82.0:
            flags.append("High Relative Humidity (>=82%)")
        if m.leaf_wetness_hours >= 9.0:
            flags.append("Prolonged Leaf Wetness (>=9h)")
        return flags

    def _to_reading_out(self, m: SensorMeasurement, station: SmartStation) -> SensorReadingOut:
        missing: list[str] = []
        if m.solar_radiation_wm2 is None:
            missing.append("Solar Radiation (Optional)")
        return SensorReadingOut(
            id=m.id,
            station_id=station.id,
            station_code=station.station_code,
            zone_name=station.zone_name,
            farm_id=m.farm_id,
            timestamp=m.recorded_at,
            connection_status=station.connection_status,  # type: ignore[arg-type]
            temperature_c=m.temperature_c,
            humidity_pct=m.humidity_pct,
            pressure_hpa=m.pressure_hpa,
            soil_moisture_pct=m.soil_moisture_pct,
            rainfall_mm=m.rainfall_mm,
            leaf_wetness_pct=m.leaf_wetness_pct,
            leaf_wetness_hours=m.leaf_wetness_hours,
            soil_temperature_c=m.soil_temperature_c,
            wind_speed_kmh=m.wind_speed_kmh,
            solar_radiation_wm2=m.solar_radiation_wm2,
            scenario_name=m.scenario_name,
            is_simulated=m.is_simulated,
            abnormal_flags=self._abnormal_flags(m),
            missing_sensors=missing,
        )

    def ingest_measurement(self, db: Session, payload: SensorMeasurementPayload, *, is_simulated: bool = False, scenario_name: str = "live") -> SensorReadingOut:
        station = (
            db.query(SmartStation)
            .filter(
                (SmartStation.station_code == payload.station_id)
                | (SmartStation.id == payload.station_id)
            )
            .first()
        )
        now = payload.timestamp or utc_now()
        if station is None:
            station = SmartStation(
                id=f"station-{uuid.uuid4().hex[:6]}",
                station_code=payload.station_id,
                farm_id=payload.farm_id,
                name=f"ESP32 Station {payload.station_id}",
                zone_name="Field Station",
                latitude=34.8124,
                longitude=10.7186,
                connection_status="simulated" if is_simulated else "online",
                battery_pct=95,
                last_seen_at=now,
            )
            db.add(station)
            db.flush()
        else:
            station.connection_status = "simulated" if is_simulated else "online"
            station.last_seen_at = now

        wet_hours = payload.leaf_wetness_hours if payload.leaf_wetness_hours is not None else round((payload.leaf_wetness / 100.0) * 14.0, 1)
        meas = SensorMeasurement(
            id=f"meas-{uuid.uuid4().hex[:8]}",
            station_id=station.id,
            farm_id=station.farm_id,
            temperature_c=payload.temperature,
            humidity_pct=payload.humidity,
            pressure_hpa=payload.pressure_hpa,
            soil_moisture_pct=payload.soil_moisture,
            rainfall_mm=payload.rainfall,
            leaf_wetness_pct=payload.leaf_wetness,
            leaf_wetness_hours=wet_hours,
            soil_temperature_c=payload.soil_temperature,
            wind_speed_kmh=payload.wind_speed,
            solar_radiation_wm2=payload.solar_radiation_wm2,
            scenario_name=scenario_name,
            is_simulated=is_simulated,
            recorded_at=now,
        )
        db.add(meas)
        db.commit()
        db.refresh(meas)

        # Generate threshold alerts clearly labeled simulated vs live
        tag = "[Simulated] " if is_simulated else ""
        if payload.soil_moisture < 20.0:
            self.notifier.create_alert(
                db,
                farm_id=station.farm_id,
                station_id=station.id,
                title=f"Low Soil Moisture ({station.station_code})",
                description=f"{tag}Soil moisture dropped to {payload.soil_moisture:.1f}% in {station.zone_name}.",
                category="Low Soil Moisture",
                severity="Warning",
                latitude=station.latitude,
                longitude=station.longitude,
                recommended_action="Check drip irrigation emitters and schedule watering.",
                is_simulated=is_simulated,
            )
        if payload.temperature >= 36.0:
            self.notifier.create_alert(
                db,
                farm_id=station.farm_id,
                station_id=station.id,
                title=f"High Temperature Alert ({station.station_code})",
                description=f"{tag}Air temperature reached {payload.temperature:.1f}°C.",
                category="High Temperature",
                severity="Warning",
                latitude=station.latitude,
                longitude=station.longitude,
                recommended_action="Monitor young trees and root-zone moisture for heat stress.",
                is_simulated=is_simulated,
            )
        if payload.humidity >= 85.0:
            self.notifier.create_alert(
                db,
                farm_id=station.farm_id,
                station_id=station.id,
                title=f"High Humidity Alert ({station.station_code})",
                description=f"{tag}Relative humidity reached {payload.humidity:.1f}% with {wet_hours:.1f}h leaf wetness.",
                category="High Humidity",
                severity="High",
                latitude=station.latitude,
                longitude=station.longitude,
                recommended_action="Scout shaded foliage for early fungal spots.",
                is_simulated=is_simulated,
            )

        return self._to_reading_out(meas, station)

    def simulate_scenario(self, db: Session, farm_id: str, scenario: SensorScenario) -> SensorReadingOut:
        station = (
            db.query(SmartStation)
            .filter(SmartStation.farm_id == farm_id)
            .order_by(SmartStation.station_code.asc())
            .first()
        )
        st_code = station.station_code if station else "ST01"
        p = SCENARIO_PRESETS[scenario]
        payload = SensorMeasurementPayload(
            station_id=st_code,
            farm_id=farm_id,
            temperature=p["temperature"],
            humidity=p["humidity"],
            pressure_hpa=p["pressure_hpa"],
            soil_moisture=p["soil_moisture"],
            rainfall=p["rainfall"],
            leaf_wetness=p["leaf_wetness"],
            leaf_wetness_hours=p["leaf_wetness_hours"],
            soil_temperature=p["soil_temperature"],
            wind_speed=p["wind_speed"],
            solar_radiation_wm2=p["solar_radiation"],
        )
        return self.ingest_measurement(db, payload, is_simulated=True, scenario_name=scenario)

    def get_latest(self, db: Session, farm_id: str) -> SensorLatestResponse:
        stations = (
            db.query(SmartStation)
            .filter(SmartStation.farm_id == farm_id)
            .order_by(SmartStation.station_code.asc())
            .all()
        )
        if not stations:
            stations = db.query(SmartStation).order_by(SmartStation.station_code.asc()).limit(1).all()
            farm_id = stations[0].farm_id if stations else farm_id

        readings: list[SensorReadingOut] = []
        station_summaries: list[SmartStationSummary] = []

        for st in stations:
            latest_m = (
                db.query(SensorMeasurement)
                .filter(SensorMeasurement.station_id == st.id)
                .order_by(SensorMeasurement.recorded_at.desc())
                .first()
            )
            if latest_m is None:
                latest_m = (
                    db.query(SensorMeasurement)
                    .filter(SensorMeasurement.farm_id == st.farm_id)
                    .order_by(SensorMeasurement.recorded_at.desc())
                    .first()
                )
            if latest_m is not None:
                readings.append(self._to_reading_out(latest_m, st))
            station_summaries.append(
                SmartStationSummary(
                    station_id=st.id,
                    station_code=st.station_code,
                    name=st.name,
                    zone_name=st.zone_name,
                    latitude=st.latitude,
                    longitude=st.longitude,
                    hardware_type=st.hardware_type,
                    connection_status=st.connection_status,  # type: ignore[arg-type]
                    battery_pct=st.battery_pct,
                    last_seen_at=st.last_seen_at,
                    latest_soil_moisture_pct=latest_m.soil_moisture_pct if latest_m else 30.0,
                )
            )

        readings.sort(key=lambda r: r.timestamp, reverse=True)
        latest_out = readings[0]
        is_sim = any(r.is_simulated for r in readings)
        return SensorLatestResponse(
            farm_id=farm_id,
            latest=latest_out,
            stations=station_summaries,
            readings_by_station=readings,
            active_scenario=latest_out.scenario_name,
            is_simulated=is_sim,
            protocols_ready=[
                "HTTP POST /api/sensors/measurements",
                "MQTT oliveshield/sensors/<farm_id>/<station_id>",
                "LoRaWAN Gateway Adapter (Prepared)",
            ],
        )

    def get_history(self, db: Session, farm_id: str, range_type: str = "daily") -> SensorHistorySeries:
        cutoff = utc_now() - (timedelta(hours=30) if range_type == "daily" else timedelta(days=7))
        rows = (
            db.query(SensorMeasurement)
            .filter(SensorMeasurement.farm_id == farm_id, SensorMeasurement.recorded_at >= cutoff)
            .order_by(SensorMeasurement.recorded_at.asc())
            .all()
        )
        points = [
            {
                "timestamp": r.recorded_at.isoformat(),
                "label": r.recorded_at.strftime("%H:%M" if range_type == "daily" else "%d/%m"),
                "temperature_c": r.temperature_c,
                "humidity_pct": r.humidity_pct,
                "pressure_hpa": r.pressure_hpa,
                "soil_moisture_pct": r.soil_moisture_pct,
                "rainfall_mm": r.rainfall_mm,
                "leaf_wetness_pct": r.leaf_wetness_pct,
                "leaf_wetness_hours": r.leaf_wetness_hours,
                "soil_temperature_c": r.soil_temperature_c,
                "wind_speed_kmh": r.wind_speed_kmh,
                "is_simulated": r.is_simulated,
            }
            for r in rows
        ]
        return SensorHistorySeries(
            farm_id=farm_id,
            range="weekly" if range_type == "weekly" else "daily",
            is_simulated=all(r.is_simulated for r in rows) if rows else True,
            points=points,
            missing_intervals_count=0,
        )
