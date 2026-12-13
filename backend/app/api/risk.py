"""Environmental Disease Risk Estimation endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.api_schemas import RiskAssessmentRequest, RiskAssessmentResponse
from app.services.risk_service import RiskService
from app.services.sensor_service import SensorService

router = APIRouter(prefix="/risk", tags=["Disease Risk Prediction"])


@router.get("/assessment", response_model=RiskAssessmentResponse, summary="Evaluate environmental disease risk from latest farm telemetry")
def get_risk_assessment(farm_id: str = Query(default="farm-sfax-01"), db: Session = Depends(get_db)) -> RiskAssessmentResponse:
    latest_res = SensorService().get_latest(db, farm_id)
    s = latest_res.latest
    return RiskService().evaluate(
        db,
        RiskAssessmentRequest(
            farm_id=farm_id,
            temperature_c=s.temperature_c,
            humidity_pct=s.humidity_pct,
            rainfall_mm_72h=max(s.rainfall_mm, 14.2 if latest_res.is_simulated else s.rainfall_mm),
            leaf_wetness_hours=s.leaf_wetness_hours,
            soil_moisture_pct=s.soil_moisture_pct,
            growth_stage="flowering",
        ),
        persist=False,
    )


@router.post("/assessment", response_model=RiskAssessmentResponse, summary="Compute custom environmental disease risk assessment")
def post_risk_assessment(payload: RiskAssessmentRequest, db: Session = Depends(get_db)) -> RiskAssessmentResponse:
    return RiskService().evaluate(db, payload, persist=True)
