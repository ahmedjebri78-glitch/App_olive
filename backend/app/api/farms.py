"""Farm management, map data, dashboard overview, and farm monitoring reports."""

from __future__ import annotations

import json
import math
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.db_models import (
    Alert,
    DiseaseAnalysis,
    DroneImage,
    DroneMission,
    Farm,
    OliveTree,
    RiskAssessment,
    SmartStation,
    utc_now,
)
from app.schemas.api_schemas import (
    FarmBoundaryUpdate,
    DashboardOverviewResponse,
    DroneMissionOut,
    FarmMapResponse,
    FarmReportResponse,
    FarmSummary,
    HistoryRecordOut,
    OliveTreeSummary,
    RiskAssessmentRequest,
    SmartStationSummary,
)
from app.services.notification_service import NotificationService
from app.services.risk_service import RiskService
from app.services.sensor_service import SensorService

router = APIRouter(tags=["Farms, Map, Dashboard & Reports"])


def _build_farm_summary(db: Session, farm: Farm) -> FarmSummary:
    trees = db.query(OliveTree).filter(OliveTree.farm_id == farm.id).all()
    healthy = sum(1 for t in trees if t.health_status == "Healthy")
    inspect = sum(1 for t in trees if t.health_status == "Needs Inspection")
    suspected = sum(1 for t in trees if t.health_status == "Suspected Disease")

    sensor_latest = SensorService().get_latest(db, farm.id)
    stations = [s for s in sensor_latest.stations]
    return FarmSummary(
        farm_id=farm.id,
        name=farm.name,
        region=farm.region,
        latitude=farm.latitude,
        longitude=farm.longitude,
        area_hectares=farm.area_hectares,
        total_trees=farm.total_trees,
        healthy_trees_count=healthy,
        inspection_trees_count=inspect,
        suspected_disease_trees_count=suspected,
        cultivar=farm.cultivar,
        health_status=farm.health_status,  # type: ignore[arg-type]
        health_score=farm.health_score,
        boundary_polygon=json.loads(farm.boundary_geojson or "[]"),
        stations=stations,
        is_simulated=farm.is_simulated,
    )


def _tree_to_summary(t: OliveTree) -> OliveTreeSummary:
    return OliveTreeSummary(
        id=t.id,
        tree_code=t.tree_code,
        farm_id=t.farm_id,
        latitude=t.latitude,
        longitude=t.longitude,
        cultivar=t.cultivar,
        planting_year=t.planting_year,
        health_status=t.health_status,  # type: ignore[arg-type]
        last_inspection_at=t.last_inspection_at,
        latest_diagnosis=t.latest_diagnosis,
        notes=t.notes,
        is_simulated=t.is_simulated,
    )


@router.get("/farms", response_model=list[FarmSummary], summary="List all olive farms")
def list_farms(db: Session = Depends(get_db)) -> list[FarmSummary]:
    farms = db.query(Farm).all()
    return [_build_farm_summary(db, f) for f in farms]


@router.get("/farms/map", response_model=FarmMapResponse, summary="Get interactive farm map layers")
def get_farm_map(farm_id: str = Query(default="farm-sfax-01"), db: Session = Depends(get_db)) -> FarmMapResponse:
    farm = db.query(Farm).filter(Farm.id == farm_id).first() or db.query(Farm).first()
    if farm is None:
        raise HTTPException(status_code=404, detail="No farms found.")
    summary = _build_farm_summary(db, farm)
    trees = db.query(OliveTree).filter(OliveTree.farm_id == farm.id).order_by(OliveTree.tree_code.asc()).all()
    drone_imgs = db.query(DroneImage).filter(DroneImage.farm_id == farm.id).order_by(DroneImage.capture_timestamp.desc()).limit(5).all()
    drone_zones = [
        {
            "image_id": d.id,
            "latitude": d.estimated_tree_lat,
            "longitude": d.estimated_tree_lon,
            "precision": d.geolocation_precision,
            "detected_issue": d.detected_issue,
            "is_suspicious": d.is_suspicious,
            "is_simulated": d.is_simulated,
        }
        for d in drone_imgs
    ]
    scans = (
        db.query(DiseaseAnalysis)
        .filter(DiseaseAnalysis.farm_id == farm.id)
        .order_by(DiseaseAnalysis.created_at.desc())
        .limit(8)
        .all()
    )
    detections = [
        {
            "analysis_id": s.id,
            "predicted_class": s.predicted_class,
            "confidence_percent": s.confidence_percent,
            "latitude": s.latitude,
            "longitude": s.longitude,
            "created_at": s.created_at.isoformat(),
            "is_demo_mode": s.is_demo_mode,
        }
        for s in scans
    ]
    return FarmMapResponse(
        farm=summary,
        trees=[_tree_to_summary(t) for t in trees],
        stations=summary.stations,
        drone_zones=drone_zones,
        recent_detections=detections,
        is_simulated=farm.is_simulated,
    )


@router.get("/farms/{farm_id}", response_model=FarmSummary, summary="Get single farm overview")
def get_farm(farm_id: str, db: Session = Depends(get_db)) -> FarmSummary:
    farm = db.query(Farm).filter(Farm.id == farm_id).first()
    if farm is None:
        raise HTTPException(status_code=404, detail="Farm not found.")
    return _build_farm_summary(db, farm)


def _polygon_area_hectares(points: list[list[float]]) -> float:
    """Area of a small lat/lng polygon (local equirectangular projection + shoelace)."""
    lat0 = math.radians(sum(p[0] for p in points) / len(points))
    r = 6_371_008.8
    xy = [(math.radians(lng) * r * math.cos(lat0), math.radians(lat) * r) for lat, lng in points]
    area = 0.0
    for (x1, y1), (x2, y2) in zip(xy, xy[1:] + xy[:1]):
        area += x1 * y2 - x2 * y1
    return abs(area) / 2 / 10_000


@router.put("/farms/{farm_id}/boundary", response_model=FarmSummary, summary="Set the farm zone (drone geofence) from map points")
def update_farm_boundary(farm_id: str, payload: FarmBoundaryUpdate, db: Session = Depends(get_db)) -> FarmSummary:
    farm = db.query(Farm).filter(Farm.id == farm_id).first()
    if farm is None:
        raise HTTPException(status_code=404, detail="Farm not found.")
    points = []
    for p in payload.polygon:
        if len(p) != 2 or not (-90 <= p[0] <= 90) or not (-180 <= p[1] <= 180):
            raise HTTPException(status_code=422, detail="Each point must be [latitude, longitude].")
        points.append([round(p[0], 7), round(p[1], 7)])
    area = _polygon_area_hectares(points)
    if area < 0.01:
        raise HTTPException(status_code=422, detail="The zone is too small (less than 100 m²).")
    if area > 50_000:
        raise HTTPException(status_code=422, detail="The zone is too large for a single farm (over 50,000 ha).")

    farm.boundary_geojson = json.dumps(points)
    farm.area_hectares = round(area, 2)
    # The farm position becomes the centre of the zone (used by the map, weather and drone).
    farm.latitude = round(sum(p[0] for p in points) / len(points), 7)
    farm.longitude = round(sum(p[1] for p in points) / len(points), 7)
    db.commit()
    db.refresh(farm)
    return _build_farm_summary(db, farm)


@router.post("/farms/{farm_id}/move-into-zone", response_model=FarmSummary, summary="Move the trees and soil nodes inside the farm zone")
def move_into_zone(farm_id: str, db: Session = Depends(get_db)) -> FarmSummary:
    """After drawing the zone somewhere else, bring trees + nodes into it, keeping their layout.

    Everything is shifted to the zone centre and shrunk if needed so it fits in ~80 % of the zone.
    """
    from app.models.db_models import PcbNode

    farm = db.query(Farm).filter(Farm.id == farm_id).first()
    if farm is None:
        raise HTTPException(status_code=404, detail="Farm not found.")
    zone = json.loads(farm.boundary_geojson or "[]")
    if len(zone) < 3:
        raise HTTPException(status_code=409, detail="Draw the farm zone first.")
    items = db.query(OliveTree).filter(OliveTree.farm_id == farm_id).all() + db.query(PcbNode).filter(PcbNode.farm_id == farm_id).all()
    if not items:
        raise HTTPException(status_code=409, detail="No trees or sensors to move.")

    k = math.cos(math.radians(farm.latitude))  # 1° of longitude is shorter than 1° of latitude

    def box(pts: list[tuple[float, float]]) -> tuple[float, float, float, float]:
        lats, lngs = [p[0] for p in pts], [p[1] for p in pts]
        return (min(lats) + max(lats)) / 2, (min(lngs) + max(lngs)) / 2, max(lats) - min(lats), (max(lngs) - min(lngs)) * k

    zc_lat, zc_lng, zh, zw = box([(p[0], p[1]) for p in zone])
    ic_lat, ic_lng, ih, iw = box([(i.latitude, i.longitude) for i in items])
    scale = min(1.0, (0.8 * zh / ih) if ih else 1.0, (0.8 * zw / iw) if iw else 1.0)
    for i in items:
        i.latitude = round(zc_lat + (i.latitude - ic_lat) * scale, 7)
        i.longitude = round(zc_lng + (i.longitude - ic_lng) * scale, 7)
    db.commit()
    db.refresh(farm)
    return _build_farm_summary(db, farm)


@router.get("/dashboard/overview", response_model=DashboardOverviewResponse, summary="Aggregated home dashboard payload")
def get_dashboard_overview(farm_id: str = Query(default="farm-sfax-01"), db: Session = Depends(get_db)) -> DashboardOverviewResponse:
    farm = db.query(Farm).filter(Farm.id == farm_id).first() or db.query(Farm).first()
    if farm is None:
        raise HTTPException(status_code=404, detail="No farms found.")
    summary = _build_farm_summary(db, farm)
    sensor_res = SensorService().get_latest(db, farm.id)
    latest_s = sensor_res.latest

    risk_out = RiskService().evaluate(
        db,
        RiskAssessmentRequest(
            farm_id=farm.id,
            temperature_c=latest_s.temperature_c,
            humidity_pct=latest_s.humidity_pct,
            rainfall_mm_72h=max(latest_s.rainfall_mm, 14.2 if sensor_res.is_simulated else latest_s.rainfall_mm),
            leaf_wetness_hours=latest_s.leaf_wetness_hours,
            soil_moisture_pct=latest_s.soil_moisture_pct,
            growth_stage="flowering",
        ),
        persist=False,
    )

    scans = (
        db.query(DiseaseAnalysis)
        .filter(DiseaseAnalysis.farm_id == farm.id)
        .order_by(DiseaseAnalysis.created_at.desc())
        .limit(4)
        .all()
    )
    activity: list[HistoryRecordOut] = []
    for s in scans:
        activity.append(
            HistoryRecordOut(
                record_id=s.id,
                record_type="leaf_scan",
                farm_id=s.farm_id,
                tree_id=s.tree_id,
                title=f"{s.predicted_class} ({s.plant_part})",
                subtitle=f"{'Demo Mode' if s.is_demo_mode else s.inference_mode} • {s.confidence_percent:.1f}% conf.",
                status_badge=s.estimated_severity,
                confidence_percent=s.confidence_percent,
                estimated_severity=s.estimated_severity,
                disease_name=s.predicted_class,
                is_simulated=s.is_demo_mode,
                created_at=s.created_at,
            )
        )
    activity.sort(key=lambda a: a.created_at, reverse=True)

    alerts = db.query(Alert).filter(Alert.farm_id == farm.id).order_by(Alert.created_at.desc()).limit(10).all()
    unread = sum(1 for a in alerts if not a.is_read)

    return DashboardOverviewResponse(
        farm=summary,
        latest_sensors=latest_s,
        risk_overview=risk_out,
        recent_activity=activity[:6],
        recent_alerts=[NotificationService.to_schema(a) for a in alerts[:5]],
        unread_alerts_count=unread,
        is_demo_mode=True,
        is_simulated_sensors=sensor_res.is_simulated,
    )


@router.get("/reports/summary", response_model=FarmReportResponse, summary="Generate farm monitoring summary report")
def get_farm_report(farm_id: str = Query(default="farm-sfax-01"), db: Session = Depends(get_db)) -> FarmReportResponse:
    farm = db.query(Farm).filter(Farm.id == farm_id).first() or db.query(Farm).first()
    if farm is None:
        raise HTTPException(status_code=404, detail="Farm not found.")
    summary = _build_farm_summary(db, farm)
    sensor_res = SensorService().get_latest(db, farm.id)
    latest_s = sensor_res.latest
    risk_out = RiskService().evaluate(
        db,
        RiskAssessmentRequest(
            farm_id=farm.id,
            temperature_c=latest_s.temperature_c,
            humidity_pct=latest_s.humidity_pct,
            rainfall_mm_72h=latest_s.rainfall_mm,
            leaf_wetness_hours=latest_s.leaf_wetness_hours,
            soil_moisture_pct=latest_s.soil_moisture_pct,
        ),
        persist=False,
    )
    scans = db.query(DiseaseAnalysis).filter(DiseaseAnalysis.farm_id == farm.id).order_by(DiseaseAnalysis.created_at.desc()).all()
    missions = db.query(DroneMission).filter(DroneMission.farm_id == farm.id).order_by(DroneMission.started_at.desc()).all()
    alerts = db.query(Alert).filter(Alert.farm_id == farm.id).order_by(Alert.created_at.desc()).limit(10).all()

    counts: dict[str, int] = {}
    for s in scans:
        if s.predicted_class not in ("Healthy Leaf", "Other / Unknown"):
            counts[s.predicted_class] = counts.get(s.predicted_class, 0) + 1
    suspected_list = [{"disease": k, "count": v} for k, v in counts.items()]

    mission_outs = [
        DroneMissionOut(
            id=m.id,
            mission_code=m.mission_code,
            farm_id=m.farm_id,
            drone_name=m.drone_name,
            flight_controller=m.flight_controller,
            companion_computer=m.companion_computer,
            parcel_name=m.parcel_name,
            status=m.status,
            battery_pct=m.battery_pct,
            altitude_m=m.altitude_m,
            images_collected=m.images_collected,
            trees_analyzed=m.trees_analyzed,
            suspicious_trees_count=m.suspicious_trees_count,
            healthy_canopy_pct=m.healthy_canopy_pct,
            stressed_canopy_pct=m.stressed_canopy_pct,
            last_latitude=m.last_latitude,
            last_longitude=m.last_longitude,
            started_at=m.started_at,
            ended_at=m.ended_at,
            is_simulated=m.is_simulated,
            summary=m.summary,
        )
        for m in missions
    ]

    prov = (
        "Data Provenance Notice: Telemetry flagged 'Simulated' and AI outputs flagged 'Demo Mode' are generated "
        "for demonstration. Environmental risk estimates indicate weather suitability only, not confirmed disease."
    )
    md = (
        f"# Senya Monitoring Report — {summary.name}\n\n"
        f"- **Generated:** {utc_now().strftime('%Y-%m-%d %H:%M UTC')}\n"
        f"- **Region / Cultivar:** {summary.region} ({summary.cultivar})\n"
        f"- **Tracked Trees:** {len(db.query(OliveTree).filter(OliveTree.farm_id == farm.id).all())} GPS-indexed "
        f"(Total orchard capacity: {summary.total_trees})\n"
        f"- **Latest Sensors ({'SIMULATED' if sensor_res.is_simulated else 'LIVE'}):** "
        f"{latest_s.temperature_c}°C, RH {latest_s.humidity_pct}%, Soil {latest_s.soil_moisture_pct}%, Leaf Wetness {latest_s.leaf_wetness_hours}h\n"
        f"- **Environmental Risk ({risk_out.risk_level}):** {risk_out.risk_score:.1f}/100\n"
        f"- **Total Image Scans:** {len(scans)}\n"
        f"- **Drone Missions Logged:** {len(mission_outs)}\n\n"
        f"_{prov}_\n"
    )

    return FarmReportResponse(
        generated_at=utc_now(),
        farm=summary,
        trees_analyzed_count=len(scans),
        suspected_diseases_summary=suspected_list,
        latest_environmental_conditions=latest_s,
        latest_risk_assessment=risk_out,
        drone_inspections_summary=mission_outs,
        recent_alerts=[NotificationService.to_schema(a) for a in alerts],
        data_provenance_note=prov,
        markdown_report=md,
    )
