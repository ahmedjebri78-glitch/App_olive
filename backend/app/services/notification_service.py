"""Centralized alert and notification service (in-app + push-ready architecture)."""

from __future__ import annotations

import uuid
from typing import Optional

from sqlalchemy.orm import Session

from app.models.db_models import Alert, utc_now
from app.schemas.api_schemas import AlertOut


class NotificationService:
    """Creates persisted agricultural alerts and exposes push-notification hook."""

    def create_alert(
        self,
        db: Session,
        *,
        farm_id: str,
        title: str,
        description: str,
        category: str,
        severity: str,
        recommended_action: str,
        tree_id: Optional[str] = None,
        station_id: Optional[str] = None,
        latitude: Optional[float] = None,
        longitude: Optional[float] = None,
        is_simulated: bool = True,
    ) -> Alert:
        alert = Alert(
            id=f"alert-{uuid.uuid4().hex[:8]}",
            farm_id=farm_id,
            tree_id=tree_id,
            station_id=station_id,
            title=title,
            description=description,
            category=category,
            severity=severity,
            latitude=latitude,
            longitude=longitude,
            recommended_action=recommended_action,
            is_read=False,
            is_simulated=is_simulated,
            created_at=utc_now(),
        )
        db.add(alert)
        db.commit()
        db.refresh(alert)
        # Future push notification dispatch hook (FCM / APNs) goes here.
        return alert

    @staticmethod
    def to_schema(alert: Alert) -> AlertOut:
        return AlertOut(
            alert_id=alert.id,
            farm_id=alert.farm_id,
            tree_id=alert.tree_id,
            station_id=alert.station_id,
            title=alert.title,
            description=alert.description,
            category=alert.category,
            severity=alert.severity,  # type: ignore[arg-type]
            latitude=alert.latitude,
            longitude=alert.longitude,
            recommended_action=alert.recommended_action,
            is_read=alert.is_read,
            is_simulated=alert.is_simulated,
            created_at=alert.created_at,
        )
