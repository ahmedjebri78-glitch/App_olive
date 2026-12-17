"""Low-cost soil PCB nodes: one node between 4 olive trees.

Sensors per node (ARM Cortex MCU):
  1. capacitive soil moisture  — PA0 (ADC_IN0), 12-bit
  2. soil EC (salinity), two stainless-steel electrodes — PB4 drive, PA4 sense (ADC), 12-bit
  3. soil temperature, DS18B20 1-Wire — PB0; corrects EC (about 2 % per °C) and gives frost/heat alerts
  4. air temperature + humidity, SHT40 I2C — PB6 SCL / PB7 SDA (top card, shaded)
The OpenWeatherMap forecast adds what is coming (rain, heat) to what the node measures now.
"""

from __future__ import annotations

import hashlib
import json
import logging
import math
import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.db_models import OliveTree, PcbNode, PcbReading, utc_now
from app.schemas.api_schemas import (
    NodeHistory,
    NodeProblem,
    NodesOverview,
    NodesWeatherSummary,
    NodeTreeRef,
    PcbNodeCreate,
    PcbNodeOut,
    PcbNodeUpdate,
    PcbReadingOut,
    PcbReadingPayload,
)
from app.services.notification_service import NotificationService

logger = logging.getLogger(__name__)

ADC_MAX = 4095
VREF = 3.3
EC_TEMP_COEF = 0.02  # EC rises about 2 % per °C; readings are reported at 25 °C
EC_WARN = 4.0  # dS/m (= mS/cm): olive yield starts to drop
EC_CRIT = 6.0  # dS/m: clear yield loss
OFFLINE_AFTER = timedelta(hours=3)
TREE_RADIUS_M = 60.0  # the 4 trees must be within this distance of the node

STATUS_RANK = {"ok": 0, "unknown": 0, "warning": 1, "offline": 1, "critical": 2}


def _aware(dt: Optional[datetime]) -> Optional[datetime]:
    if dt is None:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def _distance_m(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    r = 6_371_000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lng2 - lng1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def soil_pct(adc: int, dry: int, wet: int) -> float:
    """Capacitive sensor: higher ADC = drier. Linear between calibration points, clamped 0-100 %."""
    if dry == wet:
        return 0.0
    return round(max(0.0, min(100.0, (dry - adc) / (dry - wet) * 100.0)), 1)


def ec_from_adc(adc: int, full_scale_ms: float) -> float:
    """Linear EC estimate (mS/cm) from the sense ADC; calibrate full_scale_ms with a reference solution."""
    return round(adc / ADC_MAX * full_scale_ms, 2)


def ec_at_25(ec: float, soil_temp: Optional[float]) -> float:
    """Temperature-compensated EC (standard 25 °C reference)."""
    if soil_temp is None:
        return ec
    return round(ec / (1 + EC_TEMP_COEF * (soil_temp - 25.0)), 2)


class NodeService:
    def __init__(self) -> None:
        self.notifier = NotificationService()

    # ------------------------------------------------------------------ weather
    @staticmethod
    def weather_summary(db: Session, farm_id: str) -> tuple[Optional[NodesWeatherSummary], Optional[str]]:
        from app.services.weather_service import WeatherService

        try:
            w = WeatherService().get_weather(db, farm_id, "en")
        except HTTPException as exc:
            return None, str(exc.detail)
        except Exception:  # network etc. — nodes still work without weather
            logger.exception("Weather unavailable for node analysis")
            return None, "Weather service unavailable."
        next24 = w.next_hours[:8]
        return (
            NodesWeatherSummary(
                temperature_c=round(w.current.temperature_c, 1),
                humidity_pct=w.current.humidity_pct,
                rain_next_24h_mm=round(sum(h.rain_mm for h in next24), 1),
                max_temp_next_24h_c=round(max([h.temperature_c for h in next24] + [w.current.temperature_c]), 1),
                risk_level=w.risk.risk_level,
                description=w.current.description,
            ),
            None,
        )

    # ------------------------------------------------------------------ analysis
    @staticmethod
    def analyse(node: PcbNode, latest: Optional[PcbReading], weather: Optional[NodesWeatherSummary]) -> tuple[str, list[NodeProblem]]:
        problems: list[NodeProblem] = []
        last_seen = _aware(node.last_seen_at)
        if latest is None or last_seen is None:
            return "unknown", problems
        if not latest.is_simulated and utc_now() - last_seen > OFFLINE_AFTER:
            hours = (utc_now() - last_seen).total_seconds() / 3600
            problems.append(NodeProblem(code="offline", severity="warning", value=round(hours, 1),
                                        message=f"No data from the node for {hours:.0f} h (power, antenna or gateway?)."))
            return "offline", problems

        m = latest.soil_moisture_pct
        hot = weather is not None and weather.max_temp_next_24h_c >= 32
        dry_forecast = weather is not None and weather.rain_next_24h_mm < 1
        rain_coming = weather is not None and weather.rain_next_24h_mm >= 10

        if m < 20:
            critical = m < 12 or (hot and dry_forecast)
            extra = f" and {weather.max_temp_next_24h_c:.0f}°C expected with no rain" if weather and hot and dry_forecast else ""
            problems.append(NodeProblem(code="dry_soil", severity="critical" if critical else "warning", value=m,
                                        message=f"Dry soil ({m:.0f} %){extra}: irrigate the 4 trees soon."))
        elif m > 85:
            problems.append(NodeProblem(code="waterlogged", severity="critical" if rain_coming else "warning", value=m,
                                        message=f"Waterlogged soil ({m:.0f} %)"
                                        + (f" and {weather.rain_next_24h_mm:.0f} mm of rain coming" if rain_coming and weather else "")
                                        + ": stop irrigation, check drainage (root rot risk)."))

        t = latest.soil_temperature_c
        if t is not None:
            if t >= 32:
                problems.append(NodeProblem(code="root_heat", severity="critical" if t >= 38 else "warning", value=t,
                                            message=f"Hot soil ({t:.1f}°C): root heat stress, mulch and water early morning."))
            elif t <= 4:
                problems.append(NodeProblem(code="cold_soil", severity="warning", value=t,
                                            message=f"Cold soil ({t:.1f}°C): frost risk for roots and young trees."))

        if latest.ec25_ms_cm is not None and latest.ec25_ms_cm >= EC_WARN:
            ec = latest.ec25_ms_cm
            problems.append(NodeProblem(code="high_salinity", severity="critical" if ec >= EC_CRIT else "warning", value=ec,
                                        message=f"Salty soil (EC {ec:.1f} dS/m at 25°C): yield loss risk; leach with good water, "
                                        "check irrigation water salinity, avoid salty fertilisers."))

        at, rh = latest.air_temperature_c, latest.air_humidity_pct
        if at is not None and at <= 0:
            problems.append(NodeProblem(code="frost", severity="critical", value=at,
                                        message=f"Frost at the trees ({at:.1f}°C): protect young trees, avoid pruning now."))
        if rh is not None and at is not None and rh >= 85 and 10 <= at <= 26:
            problems.append(NodeProblem(code="fungal_local", severity="warning", value=rh,
                                        message=f"Humid air under the trees ({rh:.0f} % RH, {at:.0f}°C): peacock spot / "
                                        "anthracnose conditions, scan the leaves of the 4 trees."))
        local_heat = at is not None and at >= 38

        if weather is not None:
            if weather.risk_level in ("High", "Very High") and m >= 55:
                problems.append(NodeProblem(code="fungal_weather", severity="warning", value=weather.humidity_pct,
                                            message=f"Humid weather ({weather.humidity_pct:.0f} % RH, risk {weather.risk_level}) on wet soil: "
                                            "inspect the 4 trees for peacock spot and anthracnose."))
        heat = max(weather.max_temp_next_24h_c if weather else -99, at if at is not None else -99)
        if (local_heat or (weather is not None and weather.max_temp_next_24h_c >= 38)) and m < 30:
            problems.append(NodeProblem(code="heat_wave", severity="critical", value=heat,
                                        message=f"Heat ({heat:.0f}°C) with low soil water: irrigate before the heat."))

        if any(p.severity == "critical" for p in problems):
            return "critical", problems
        if problems:
            return "warning", problems
        return "ok", problems

    # ------------------------------------------------------------------ helpers
    @staticmethod
    def _latest(db: Session, node_id: str) -> Optional[PcbReading]:
        return db.query(PcbReading).filter(PcbReading.node_id == node_id).order_by(PcbReading.recorded_at.desc()).first()

    @staticmethod
    def _reading_out(r: PcbReading) -> PcbReadingOut:
        return PcbReadingOut(
            recorded_at=_aware(r.recorded_at),
            soil_moisture_adc=r.soil_moisture_adc,
            soil_moisture_pct=r.soil_moisture_pct,
            soil_temperature_c=r.soil_temperature_c,
            ec_adc=r.ec_adc,
            ec_ms_cm=r.ec_ms_cm,
            ec25_ms_cm=r.ec25_ms_cm,
            air_temperature_c=r.air_temperature_c,
            air_humidity_pct=r.air_humidity_pct,
            is_simulated=r.is_simulated,
        )

    @staticmethod
    def _nearest_trees(db: Session, farm_id: str, lat: float, lng: float, n: int = 4) -> list[OliveTree]:
        trees = db.query(OliveTree).filter(OliveTree.farm_id == farm_id).all()
        ranked = sorted(trees, key=lambda t: _distance_m(lat, lng, t.latitude, t.longitude))
        return [t for t in ranked[:n] if _distance_m(lat, lng, t.latitude, t.longitude) <= TREE_RADIUS_M]

    def _node_out(self, db: Session, node: PcbNode, weather: Optional[NodesWeatherSummary]) -> PcbNodeOut:
        latest = self._latest(db, node.id)
        status, problems = self.analyse(node, latest, weather)
        ids = json.loads(node.tree_ids_json or "[]")
        trees = db.query(OliveTree).filter(OliveTree.id.in_(ids)).all() if ids else []
        return PcbNodeOut(
            id=node.id,
            node_code=node.node_code,
            farm_id=node.farm_id,
            name=node.name,
            latitude=node.latitude,
            longitude=node.longitude,
            trees=[NodeTreeRef(id=t.id, tree_code=t.tree_code, latitude=t.latitude, longitude=t.longitude) for t in trees],
            soil_dry_adc=node.soil_dry_adc,
            soil_wet_adc=node.soil_wet_adc,
            ec_full_scale_ms=node.ec_full_scale_ms,
            status=status,  # type: ignore[arg-type]
            problems=problems,
            latest=self._reading_out(latest) if latest else None,
            last_seen_at=_aware(node.last_seen_at),
        )

    def _get(self, db: Session, node_id: str) -> PcbNode:
        node = db.query(PcbNode).filter((PcbNode.id == node_id) | (PcbNode.node_code == node_id)).first()
        if node is None:
            raise HTTPException(status_code=404, detail="Node not found.")
        return node

    # ------------------------------------------------------------------ API
    def overview(self, db: Session, farm_id: str) -> NodesOverview:
        nodes = db.query(PcbNode).filter(PcbNode.farm_id == farm_id).order_by(PcbNode.node_code.asc()).all()
        weather, weather_error = self.weather_summary(db, farm_id)
        outs = [self._node_out(db, n, weather) for n in nodes]
        counts = {k: sum(1 for o in outs if o.status == k) for k in ("ok", "warning", "critical", "offline", "unknown")}
        return NodesOverview(
            farm_id=farm_id,
            nodes=outs,
            counts=counts,
            weather=weather,
            weather_error=weather_error,
            is_simulated=any(o.latest is not None and o.latest.is_simulated for o in outs),
        )

    def create(self, db: Session, req: PcbNodeCreate) -> PcbNodeOut:
        if db.query(PcbNode).filter(PcbNode.node_code == req.node_code).first():
            raise HTTPException(status_code=409, detail=f"A node with code {req.node_code} already exists.")
        trees = self._nearest_trees(db, req.farm_id, req.latitude, req.longitude)
        node = PcbNode(
            id=f"node-{uuid.uuid4().hex[:8]}",
            node_code=req.node_code.strip(),
            farm_id=req.farm_id,
            name=req.name.strip() or f"Node {req.node_code.strip()}",
            latitude=req.latitude,
            longitude=req.longitude,
            tree_ids_json=json.dumps([t.id for t in trees]),
            soil_dry_adc=req.soil_dry_adc,
            soil_wet_adc=req.soil_wet_adc,
            ec_full_scale_ms=req.ec_full_scale_ms,
        )
        db.add(node)
        db.commit()
        return self._node_out(db, node, None)

    def update(self, db: Session, node_id: str, req: PcbNodeUpdate) -> PcbNodeOut:
        node = self._get(db, node_id)
        data = req.model_dump(exclude_none=True)
        for k, v in data.items():
            setattr(node, k, v.strip() if isinstance(v, str) else v)
        if "latitude" in data or "longitude" in data:
            node.tree_ids_json = json.dumps([t.id for t in self._nearest_trees(db, node.farm_id, node.latitude, node.longitude)])
        db.commit()
        return self._node_out(db, node, None)

    def delete(self, db: Session, node_id: str) -> None:
        node = self._get(db, node_id)
        db.query(PcbReading).filter(PcbReading.node_id == node.id).delete()
        db.delete(node)
        db.commit()

    def history(self, db: Session, node_id: str, hours: int = 48) -> NodeHistory:
        node = self._get(db, node_id)
        rows = (
            db.query(PcbReading)
            .filter(PcbReading.node_id == node.id, PcbReading.recorded_at >= utc_now() - timedelta(hours=hours))
            .order_by(PcbReading.recorded_at.asc())
            .all()
        )
        return NodeHistory(node_id=node.id, points=[self._reading_out(r) for r in rows])

    def ingest(self, db: Session, payload: PcbReadingPayload, *, is_simulated: bool = False) -> PcbNodeOut:
        node = db.query(PcbNode).filter(PcbNode.node_code == payload.node_code).first()
        if node is None:
            raise HTTPException(status_code=404, detail=f"Unknown node {payload.node_code}: add it on the map first.")
        now = payload.timestamp or utc_now()
        ec = ec_from_adc(payload.ec_adc, node.ec_full_scale_ms) if payload.ec_adc is not None else None
        reading = PcbReading(
            id=f"pcbr-{uuid.uuid4().hex[:8]}",
            node_id=node.id,
            farm_id=node.farm_id,
            soil_moisture_adc=payload.soil_moisture_adc,
            soil_moisture_pct=soil_pct(payload.soil_moisture_adc, node.soil_dry_adc, node.soil_wet_adc),
            soil_temperature_c=payload.soil_temperature_c,
            ec_adc=payload.ec_adc,
            ec_ms_cm=ec,
            ec25_ms_cm=ec_at_25(ec, payload.soil_temperature_c) if ec is not None else None,
            air_temperature_c=payload.air_temperature_c,
            air_humidity_pct=payload.air_humidity_pct,
            is_simulated=is_simulated,
            recorded_at=now,
        )
        db.add(reading)
        node.last_seen_at = now
        db.flush()

        weather, _ = self.weather_summary(db, node.farm_id)
        status, problems = self.analyse(node, reading, weather)
        previous = node.status
        node.status = status
        db.commit()

        # Alert only when the node gets worse, so a farmer is not spammed every reading.
        if status in ("warning", "critical") and STATUS_RANK[status] > STATUS_RANK.get(previous, 0):
            self.notifier.create_alert(
                db,
                farm_id=node.farm_id,
                title=f"Soil node {node.node_code}: {'critical' if status == 'critical' else 'check needed'}",
                description=("[Simulated] " if is_simulated else "") + " ".join(p.message for p in problems),
                category="Soil Node",
                severity="High" if status == "critical" else "Warning",
                latitude=node.latitude,
                longitude=node.longitude,
                recommended_action=problems[0].message if problems else "Inspect the 4 trees around the node.",
                is_simulated=is_simulated,
            )
        return self._node_out(db, node, weather)

    def simulate(self, db: Session, farm_id: str) -> NodesOverview:
        """Demo readings for every node of the farm (clearly marked simulated)."""
        nodes = db.query(PcbNode).filter(PcbNode.farm_id == farm_id).all()
        if not nodes:
            raise HTTPException(status_code=409, detail="Add at least one node on the map first.")
        for i, node in enumerate(nodes):
            self.ingest(db, PcbReadingPayload(node_code=node.node_code, **demo_values(node.node_code, i)), is_simulated=True)
        return self.overview(db, farm_id)

    # ------------------------------------------------------------------ for the assistant / weather
    @staticmethod
    def farm_soil_moisture(db: Session, farm_id: str) -> Optional[float]:
        """Average soil moisture of real (non-simulated) node readings from the last 6 h."""
        rows = (
            db.query(PcbReading)
            .filter(PcbReading.farm_id == farm_id, PcbReading.is_simulated == False,  # noqa: E712
                    PcbReading.recorded_at >= utc_now() - timedelta(hours=6))
            .all()
        )
        return round(sum(r.soil_moisture_pct for r in rows) / len(rows), 1) if rows else None

    def context_lines(self, db: Session, farm_id: str) -> list[str]:
        """Short text describing every node, for the AI assistant."""
        ov = self.overview(db, farm_id)
        lines = []
        for n in ov.nodes:
            trees = ", ".join(t.tree_code for t in n.trees) or "no trees linked"
            if n.latest:
                l = n.latest
                vals = f"soil moisture {l.soil_moisture_pct:.0f} %"
                if l.soil_temperature_c is not None:
                    vals += f", soil temp {l.soil_temperature_c:.1f}°C"
                if l.ec25_ms_cm is not None:
                    vals += f", salinity EC {l.ec25_ms_cm:.1f} dS/m"
                if l.air_temperature_c is not None:
                    vals += f", air {l.air_temperature_c:.0f}°C"
                if l.air_humidity_pct is not None:
                    vals += f" {l.air_humidity_pct:.0f} % RH"
                if l.is_simulated:
                    vals += " (simulated)"
            else:
                vals = "no data yet"
            issues = "; ".join(p.message for p in n.problems) or "no problem"
            lines.append(f"{n.node_code} [{n.status}] trees {trees}: {vals}. {issues}")
        return lines


DEMO_PROFILES = [
    # (soil ADC, EC ADC, extra soil °C, air RH) — most nodes fine, one dry, one salty, one wet + humid
    (2150, 1300, 0.0, 62.0),
    (2720, 1500, 1.5, 48.0),
    (2050, 3300, 0.5, 58.0),
    (1450, 1100, -1.0, 88.0),
    (2300, 1700, 0.0, 60.0),
    (2850, 2400, 4.0, 40.0),
]


def demo_values(code: str, index: int) -> dict:
    """Deterministic but varied demo readings for the simulator."""
    h = int(hashlib.sha256(code.encode()).hexdigest()[:6], 16)
    moist, ec, extra_t, rh = DEMO_PROFILES[index % len(DEMO_PROFILES)]
    return {
        "soil_moisture_adc": moist + h % 120,
        "ec_adc": ec + h % 90,
        "soil_temperature_c": round(16.5 + (h % 40) / 10 + extra_t, 1),
        "air_temperature_c": round(18.0 + (h % 50) / 10, 1),
        "air_humidity_pct": rh,
    }
