"""Central alert and notification endpoints."""

from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.db_models import Alert
from app.schemas.api_schemas import AlertOut
from app.services.notification_service import NotificationService

router = APIRouter(prefix="/alerts", tags=["Alerts & Notifications"])


@router.get("", response_model=list[AlertOut], summary="List farm alerts and notifications")
def list_alerts(farm_id: Optional[str] = Query(default=None), db: Session = Depends(get_db)) -> list[AlertOut]:
    q = db.query(Alert)
    if farm_id:
        q = q.filter(Alert.farm_id == farm_id)
    rows = q.order_by(Alert.created_at.desc()).all()
    return [NotificationService.to_schema(a) for a in rows]


@router.post("/{alert_id}/read", response_model=AlertOut, summary="Mark an alert as read")
def mark_alert_read(alert_id: str, db: Session = Depends(get_db)) -> AlertOut:
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if alert is None:
        raise HTTPException(status_code=404, detail="Alert not found.")
    alert.is_read = True
    db.commit()
    db.refresh(alert)
    return NotificationService.to_schema(alert)
