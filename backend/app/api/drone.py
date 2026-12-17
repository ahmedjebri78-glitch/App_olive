"""Drone monitoring, mission history, aerial image analysis, and MAVLink/Raspberry Pi architecture."""

from __future__ import annotations

import hashlib
import json
import uuid
from datetime import timedelta
from typing import Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.db_models import DroneImage, DroneMission, Farm, utc_now
from app.schemas.api_schemas import (
    DroneDashboardResponse,
    DroneImageAnalyzeOut,
    DroneMissionCreateRequest,
    DroneMissionOut,
)
from app.services.geolocation_service import GeolocationService
from app.services.notification_service import NotificationService

router = APIRouter(prefix="/drone", tags=["Drone Monitoring & UAV"])


def _mission_out(m: DroneMission) -> DroneMissionOut:
    return DroneMissionOut(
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


def _image_out(img: DroneImage, recommendations: Optional[list[str]] = None) -> DroneImageAnalyzeOut:
    return DroneImageAnalyzeOut(
        id=img.id,
        mission_id=img.mission_id,
        farm_id=img.farm_id,
        filename=img.filename,
        capture_timestamp=img.capture_timestamp,
        drone_latitude=img.drone_latitude,
        drone_longitude=img.drone_longitude,
        altitude_m=img.altitude_m,
        gimbal_pitch_deg=img.gimbal_pitch_deg,
        camera_yaw_deg=img.camera_yaw_deg,
        rtk_available=img.rtk_available,
        estimated_tree_lat=img.estimated_tree_lat,
        estimated_tree_lon=img.estimated_tree_lon,
        geolocation_precision=img.geolocation_precision,
        detected_issue=img.detected_issue,
        confidence_percent=img.confidence_percent,
        is_suspicious=img.is_suspicious,
        zones=json.loads(img.zones_json or "[]"),
        recommendations=recommendations
        or [
            "Verify flagged trees on the ground using close-up smartphone leaf scans.",
            "Treat drone GPS coordinates as approximate unless RTK/PPK calibration is active.",
        ],
        is_simulated=img.is_simulated,
    )


@router.get("/dashboard", response_model=DroneDashboardResponse, summary="Get Drone dashboard telemetry and missions")
def get_drone_dashboard(farm_id: str = Query(default="farm-sfax-01"), db: Session = Depends(get_db)) -> DroneDashboardResponse:
    farm = db.query(Farm).filter(Farm.id == farm_id).first()
    missions = (
        db.query(DroneMission)
        .filter(DroneMission.farm_id == farm_id)
        .order_by(DroneMission.started_at.desc())
        .all()
    )
    images = (
        db.query(DroneImage)
        .filter(DroneImage.farm_id == farm_id)
        .order_by(DroneImage.capture_timestamp.desc())
        .limit(8)
        .all()
    )
    latest = missions[0] if missions else None
    return DroneDashboardResponse(
        farm_id=farm_id,
        drone_name=latest.drone_name if latest else "Senya UAV-Alpha (Simulated)",
        connection_status="Simulated Telemetry (MAVLink Stub Ready)",
        battery_pct=latest.battery_pct if latest else 82,
        last_inspection=latest.ended_at or latest.started_at if latest else None,
        total_images_collected=sum(m.images_collected for m in missions),
        total_suspicious_trees=latest.suspicious_trees_count if latest else 0,
        mission_status=latest.status if latest else "standby",
        last_latitude=latest.last_latitude if latest else (farm.latitude if farm else 34.8124),
        last_longitude=latest.last_longitude if latest else (farm.longitude if farm else 10.7186),
        architecture_note=(
            "Flight Controller (Pixhawk/ArduPilot via MAVLink) manages flight stabilization & motor control; "
            "Raspberry Pi Companion Computer handles edge RGB/multispectral vision & telemetry upload. "
            "No autonomous obstacle avoidance is claimed."
        ),
        mavlink_ready=True,
        is_simulated=all(m.is_simulated for m in missions) if missions else True,
        missions=[_mission_out(m) for m in missions],
        recent_images=[_image_out(i) for i in images],
    )


@router.get("/missions", response_model=list[DroneMissionOut], summary="List drone inspection missions")
def list_drone_missions(farm_id: Optional[str] = Query(default=None), db: Session = Depends(get_db)) -> list[DroneMissionOut]:
    q = db.query(DroneMission)
    if farm_id:
        q = q.filter(DroneMission.farm_id == farm_id)
    return [_mission_out(m) for m in q.order_by(DroneMission.started_at.desc()).all()]


@router.post("/missions", response_model=DroneMissionOut, summary="Create or simulate a drone inspection mission")
def create_drone_mission(payload: DroneMissionCreateRequest, db: Session = Depends(get_db)) -> DroneMissionOut:
    farm = db.query(Farm).filter(Farm.id == payload.farm_id).first()
    if farm is None:
        raise HTTPException(status_code=404, detail="Farm not found.")
    geofence = json.loads(farm.boundary_geojson or "[]")
    if len(geofence) < 3:
        raise HTTPException(status_code=409, detail="Define the farm zone (drone geofence) on the map before launching a mission.")
    center_lat = sum(p[0] for p in geofence) / len(geofence)
    center_lng = sum(p[1] for p in geofence) / len(geofence)
    now = utc_now()
    count = db.query(DroneMission).filter(DroneMission.farm_id == farm.id).count()
    mission = DroneMission(
        id=f"mission-{uuid.uuid4().hex[:8]}",
        mission_code=f"UAV-{count + 15:03d}",
        farm_id=farm.id,
        drone_name=payload.drone_name,
        parcel_name=payload.parcel_name,
        status="completed",
        battery_pct=84,
        altitude_m=payload.altitude_m,
        images_collected=28,
        trees_analyzed=160,
        suspicious_trees_count=8,
        healthy_canopy_pct=90.5,
        stressed_canopy_pct=9.5,
        last_latitude=center_lat,
        last_longitude=center_lng,
        started_at=now - timedelta(minutes=18),
        ended_at=now,
        is_simulated=True,
        summary=(
            f"Simulated aerial pass over {payload.parcel_name} at {payload.altitude_m:.0f}m altitude, "
            f"inside the farm geofence ({len(geofence)} points, {farm.area_hectares:.2f} ha)."
        ),
    )
    db.add(mission)
    db.commit()
    db.refresh(mission)

    NotificationService().create_alert(
        db,
        farm_id=farm.id,
        title=f"Drone Inspection Completed ({mission.mission_code})",
        description=(
            f"[Simulated UAV] Inspected {mission.trees_analyzed} trees in {mission.parcel_name}; "
            f"{mission.suspicious_trees_count} suspicious canopies flagged."
        ),
        category="Drone Inspection Completed",
        severity="Info",
        latitude=mission.last_latitude,
        longitude=mission.last_longitude,
        recommended_action="Open Farm Map to inspect approximate aerial markers and scout suspicious trees.",
        is_simulated=True,
    )
    return _mission_out(mission)


@router.post("/images", response_model=DroneImageAnalyzeOut, summary="Upload & analyze a drone image with approximate geolocation")
async def upload_drone_image(
    file: Optional[UploadFile] = File(default=None),
    farm_id: str = Form(default="farm-sfax-01"),
    mission_id: Optional[str] = Form(default=None),
    drone_latitude: Optional[float] = Form(default=None),
    drone_longitude: Optional[float] = Form(default=None),
    altitude_m: float = Form(default=40.0),
    gimbal_pitch_deg: float = Form(default=-75.0),
    camera_yaw_deg: float = Form(default=35.0),
    rtk_available: bool = Form(default=False),
    db: Session = Depends(get_db),
) -> DroneImageAnalyzeOut:
    farm = db.query(Farm).filter(Farm.id == farm_id).first()
    if farm is None:
        raise HTTPException(status_code=404, detail="Farm not found.")

    mission = (
        db.query(DroneMission).filter(DroneMission.id == mission_id).first()
        if mission_id
        else db.query(DroneMission).filter(DroneMission.farm_id == farm_id).order_by(DroneMission.started_at.desc()).first()
    )
    if mission is None:
        mission = DroneMission(
            id=f"mission-{uuid.uuid4().hex[:8]}",
            mission_code="UAV-SIM-01",
            farm_id=farm.id,
            parcel_name="Default Block",
            last_latitude=farm.latitude,
            last_longitude=farm.longitude,
            is_simulated=True,
            summary="Auto-created simulated mission.",
        )
        db.add(mission)
        db.flush()

    raw_bytes = await file.read() if file is not None else b"simulated-drone-frame"
    filename = (file.filename or "drone_capture.jpg") if file is not None else "drone_demo_frame.jpg"
    d_lat = drone_latitude if drone_latitude is not None else farm.latitude + 0.0012
    d_lon = drone_longitude if drone_longitude is not None else farm.longitude - 0.0008

    geo = GeolocationService().estimate_tree_coordinates(
        drone_lat=d_lat,
        drone_lon=d_lon,
        altitude_m=altitude_m,
        gimbal_pitch_deg=gimbal_pitch_deg,
        camera_yaw_deg=camera_yaw_deg,
        rtk_available=rtk_available,
    )

    digest = hashlib.sha256(raw_bytes or filename.encode("utf-8")).digest()
    conf = round(74.0 + (digest[0] % 16), 1)
    zones = [
        {
            "zone_id": "Z-A1",
            "label": "Healthy Canopy Sector",
            "status": "Healthy",
            "x": 0.10,
            "y": 0.16,
            "width": 0.34,
            "height": 0.30,
            "estimated_affected_trees": 0,
        },
        {
            "zone_id": "Z-B2",
            "label": "Suspected Foliar Discoloration",
            "status": "Suspected Disease",
            "x": 0.52,
            "y": 0.22,
            "width": 0.32,
            "height": 0.28,
            "estimated_affected_trees": 11,
        },
    ]

    img_row = DroneImage(
        id=f"dimg-{uuid.uuid4().hex[:8]}",
        mission_id=mission.id,
        farm_id=farm.id,
        filename=filename,
        capture_timestamp=utc_now(),
        drone_latitude=d_lat,
        drone_longitude=d_lon,
        altitude_m=altitude_m,
        gimbal_pitch_deg=gimbal_pitch_deg,
        camera_yaw_deg=camera_yaw_deg,
        rtk_available=rtk_available,
        estimated_tree_lat=geo.estimated_latitude,
        estimated_tree_lon=geo.estimated_longitude,
        geolocation_precision=geo.precision_label,
        detected_issue="Canopy Stress / Possible Peacock Spot Zone (Demo)",
        confidence_percent=conf,
        is_suspicious=True,
        zones_json=json.dumps(zones),
        is_simulated=True,
    )
    mission.images_collected += 1
    db.add(img_row)
    db.commit()
    db.refresh(img_row)

    NotificationService().create_alert(
        db,
        farm_id=farm.id,
        title="Suspicious Canopy Zone Flagged by Drone",
        description=(
            f"[Demo UAV] Aerial image '{filename}' flagged possible canopy anomaly ({conf:.1f}% model confidence). "
            f"Location: {geo.precision_label}."
        ),
        category="Suspected Disease Detected",
        severity="Warning",
        latitude=geo.estimated_latitude,
        longitude=geo.estimated_longitude,
        recommended_action="Scout the approximate coordinates on foot and capture close-up leaf scans.",
        is_simulated=True,
    )

    return _image_out(
        img_row,
        recommendations=[
            f"Ground-scout coordinates ({geo.estimated_latitude:.5f}, {geo.estimated_longitude:.5f}) — {geo.precision_label}.",
            "Submit close-up leaf photos in AI Disease Detection before taking any intervention.",
        ],
    )
