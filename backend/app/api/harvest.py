"""Harvest records per tree and the season yield report (best zone, and why the others gave less)."""

from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.api_schemas import HarvestRecordOut, HarvestReport, HarvestSaveRequest
from app.services.harvest_service import HarvestService

router = APIRouter(prefix="/harvest", tags=["Harvest & yield report"])


@router.get("", response_model=list[HarvestRecordOut], summary="Harvest entered for a season")
def list_harvest(
    farm_id: str = Query(default="farm-sfax-01"), season: int = Query(..., ge=2000, le=2100), db: Session = Depends(get_db)
) -> list[HarvestRecordOut]:
    return HarvestService().list(db, farm_id, season)


@router.get("/seasons", response_model=list[int], summary="Seasons that have a harvest")
def list_seasons(farm_id: str = Query(default="farm-sfax-01"), db: Session = Depends(get_db)) -> list[int]:
    return HarvestService.seasons(db, farm_id)


@router.put("", response_model=list[HarvestRecordOut], summary="Enter or correct the harvest of trees (olives kg, oil L)")
def save_harvest(payload: HarvestSaveRequest, db: Session = Depends(get_db)) -> list[HarvestRecordOut]:
    return HarvestService().save(db, payload)


@router.delete("/{record_id}", status_code=204, summary="Delete one harvest record")
def delete_harvest(record_id: str, db: Session = Depends(get_db)) -> Response:
    HarvestService.delete(db, record_id)
    return Response(status_code=204)


@router.get("/report", response_model=HarvestReport, summary="Season report: which zone gave the most oil and why")
async def harvest_report(
    farm_id: str = Query(default="farm-sfax-01"),
    season: int = Query(..., ge=2000, le=2100),
    lang: Literal["fr", "ar", "en"] = Query(default="fr"),
    ai: bool = Query(default=True, description="Add the assistant's written analysis"),
    db: Session = Depends(get_db),
) -> HarvestReport:
    svc = HarvestService()
    report = svc.build(db, farm_id, season, lang)
    if ai:
        text = await svc.ai_summary(report, lang)
        if text:
            report.summary, report.summary_is_ai = text, True
    report.markdown = svc.markdown(report, lang)
    return report
