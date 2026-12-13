"""Unified analysis history endpoints with filtering by farm, tree, disease, and type."""

from __future__ import annotations

import json
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.db_models import DiseaseAnalysis, DroneMission, OliveTree, RiskAssessment
from app.schemas.api_schemas import HistoryRecordOut

router = APIRouter(prefix="/history", tags=["Analysis History"])


@router.get("", response_model=list[HistoryRecordOut], summary="List unified farm analysis history")
def list_history(
    farm_id: Optional[str] = Query(default=None),
    tree_id: Optional[str] = Query(default=None),
    disease: Optional[str] = Query(default=None),
    record_type: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
) -> list[HistoryRecordOut]:
    records: list[HistoryRecordOut] = []
    tree_map = {t.id: t.tree_code for t in db.query(OliveTree).all()}

    if record_type in (None, "leaf_scan"):
        q = db.query(DiseaseAnalysis)
        if farm_id:
            q = q.filter(DiseaseAnalysis.farm_id == farm_id)
        if tree_id:
            q = q.filter(DiseaseAnalysis.tree_id == tree_id)
        if disease:
            q = q.filter(DiseaseAnalysis.predicted_class.ilike(f"%{disease}%"))
        for s in q.all():
            records.append(
                HistoryRecordOut(
                    record_id=s.id,
                    record_type="leaf_scan",
                    farm_id=s.farm_id,
                    tree_id=s.tree_id,
                    tree_code=tree_map.get(s.tree_id) if s.tree_id else None,
                    title=f"{s.predicted_class} – {s.plant_part.capitalize()} Scan",
                    subtitle=f"{'Demo Mode' if s.is_demo_mode else s.inference_mode} • {s.model_version}",
                    status_badge=f"{s.confidence_percent:.1f}% conf.",
                    confidence_percent=s.confidence_percent,
                    estimated_severity=s.estimated_severity,
                    disease_name=s.predicted_class,
                    is_simulated=s.is_demo_mode,
                    created_at=s.created_at,
                    details={
                        "scientific_name": s.scientific_name,
                        "plant_part": s.plant_part,
                        "affected_regions": json.loads(s.affected_regions_json or "[]"),
                        "recommendations": json.loads(s.recommendations_json or "[]"),
                        "env_snapshot": json.loads(s.env_snapshot_json or "{}"),
                        "farmer_observations": s.farmer_observations,
                        "latitude": s.latitude,
                        "longitude": s.longitude,
                        "is_uncertain": s.is_uncertain,
                        "is_unknown_class": s.is_unknown_class,
                    },
                )
            )

    if record_type in (None, "drone_analysis") and not tree_id and not disease:
        q = db.query(DroneMission)
        if farm_id:
            q = q.filter(DroneMission.farm_id == farm_id)
        for m in q.all():
            records.append(
                HistoryRecordOut(
                    record_id=m.id,
                    record_type="drone_analysis",
                    farm_id=m.farm_id,
                    title=f"Drone {m.mission_code} – {m.parcel_name}",
                    subtitle=f"{m.trees_analyzed} trees analyzed • {m.altitude_m:.0f}m",
                    status_badge=f"{m.stressed_canopy_pct:.1f}% Stressed",
                    is_simulated=m.is_simulated,
                    created_at=m.started_at,
                    details={
                        "summary": m.summary,
                        "healthy_canopy_pct": m.healthy_canopy_pct,
                        "stressed_canopy_pct": m.stressed_canopy_pct,
                        "suspicious_trees_count": m.suspicious_trees_count,
                    },
                )
            )

    if record_type in (None, "risk_prediction") and not tree_id and not disease:
        q = db.query(RiskAssessment)
        if farm_id:
            q = q.filter(RiskAssessment.farm_id == farm_id)
        for r in q.all():
            records.append(
                HistoryRecordOut(
                    record_id=r.id,
                    record_type="risk_prediction",
                    farm_id=r.farm_id,
                    title=f"Environmental Risk – {r.growth_stage.replace('_', ' ').title()}",
                    subtitle=f"{r.model_mode} • {r.risk_score:.1f}/100",
                    status_badge=r.risk_level,
                    is_simulated=r.is_demo_mode,
                    created_at=r.created_at,
                    details={
                        "risk_score": r.risk_score,
                        "primary_diseases": json.loads(r.primary_diseases_json or "[]"),
                        "recommendations": json.loads(r.recommendations_json or "[]"),
                    },
                )
            )

    records.sort(key=lambda rec: rec.created_at, reverse=True)
    return records


@router.get("/{record_id}", response_model=HistoryRecordOut, summary="Get single history entry details")
def get_history_detail(record_id: str, db: Session = Depends(get_db)) -> HistoryRecordOut:
    for item in list_history(db=db):
        if item.record_id == record_id:
            return item
    raise HTTPException(status_code=404, detail="History record not found.")
