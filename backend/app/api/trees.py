"""Olive tree registry, GPS management, farmer notes, and tree history endpoints."""

from __future__ import annotations

import json
import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.db_models import DiseaseAnalysis, Farm, OliveTree
from app.schemas.api_schemas import (
    OliveTreeCreateRequest,
    OliveTreeDetailResponse,
    OliveTreeNoteRequest,
    OliveTreeSummary,
)

router = APIRouter(prefix="/trees", tags=["Olive Tree Management"])


def _to_summary(t: OliveTree) -> OliveTreeSummary:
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


@router.get("", response_model=list[OliveTreeSummary], summary="List olive trees for a farm")
def list_trees(farm_id: Optional[str] = Query(default=None), db: Session = Depends(get_db)) -> list[OliveTreeSummary]:
    q = db.query(OliveTree)
    if farm_id:
        q = q.filter(OliveTree.farm_id == farm_id)
    trees = q.order_by(OliveTree.tree_code.asc()).all()
    return [_to_summary(t) for t in trees]


@router.post("", response_model=OliveTreeSummary, summary="Register a new olive tree with GPS coordinates")
def create_tree(payload: OliveTreeCreateRequest, db: Session = Depends(get_db)) -> OliveTreeSummary:
    farm = db.query(Farm).filter(Farm.id == payload.farm_id).first()
    if farm is None:
        raise HTTPException(status_code=404, detail="Farm not found.")
    count = db.query(OliveTree).filter(OliveTree.farm_id == farm.id).count()
    code = (payload.tree_code or f"OL-{count + 10:03d}").strip().upper()
    tree = OliveTree(
        id=f"tree-{uuid.uuid4().hex[:8]}",
        tree_code=code,
        farm_id=farm.id,
        latitude=payload.latitude,
        longitude=payload.longitude,
        cultivar=payload.cultivar,
        planting_year=payload.planting_year,
        health_status=payload.health_status,
        latest_diagnosis="Registered - Awaiting scan",
        notes=payload.notes,
        is_simulated=payload.is_simulated,
    )
    db.add(tree)
    db.commit()
    db.refresh(tree)
    return _to_summary(tree)


@router.get("/{tree_id}", response_model=OliveTreeDetailResponse, summary="Get detailed tree health & history")
def get_tree_details(tree_id: str, db: Session = Depends(get_db)) -> OliveTreeDetailResponse:
    tree = db.query(OliveTree).filter((OliveTree.id == tree_id) | (OliveTree.tree_code == tree_id)).first()
    if tree is None:
        raise HTTPException(status_code=404, detail="Olive tree not found.")
    farm = db.query(Farm).filter(Farm.id == tree.farm_id).first()
    analyses = (
        db.query(DiseaseAnalysis)
        .filter(DiseaseAnalysis.tree_id == tree.id)
        .order_by(DiseaseAnalysis.created_at.desc())
        .all()
    )
    env_ctx = _tree_environment(db, tree)
    analyses_out = [
        {
            "analysis_id": a.id,
            "predicted_class": a.predicted_class,
            "scientific_name": a.scientific_name,
            "confidence_percent": a.confidence_percent,
            "estimated_severity": a.estimated_severity,
            "plant_part": a.plant_part,
            "image_filename": a.image_filename,
            "recommendations": json.loads(a.recommendations_json or "[]"),
            "is_demo_mode": a.is_demo_mode,
            "created_at": a.created_at.isoformat(),
        }
        for a in analyses
    ]
    monitoring_hist = [
        {
            "event": a["predicted_class"],
            "date": a["created_at"],
            "confidence": f"{a['confidence_percent']:.1f}%",
            "severity": a["estimated_severity"],
        }
        for a in analyses_out
    ]
    return OliveTreeDetailResponse(
        tree=_to_summary(tree),
        farm_name=farm.name if farm else tree.farm_id,
        analyses=analyses_out,
        environmental_context=env_ctx,
        monitoring_history=monitoring_hist,
    )


@router.post("/{tree_id}/notes", response_model=OliveTreeSummary, summary="Add manual farmer observation to a tree")
def add_tree_note(tree_id: str, payload: OliveTreeNoteRequest, db: Session = Depends(get_db)) -> OliveTreeSummary:
    tree = db.query(OliveTree).filter((OliveTree.id == tree_id) | (OliveTree.tree_code == tree_id)).first()
    if tree is None:
        raise HTTPException(status_code=404, detail="Olive tree not found.")
    existing = tree.notes.strip()
    tree.notes = f"{existing}\n• {payload.note.strip()}" if existing else f"• {payload.note.strip()}"
    if payload.health_status:
        tree.health_status = payload.health_status
    db.commit()
    db.refresh(tree)
    return _to_summary(tree)


@router.get("/{tree_id}/history", summary="Get disease analysis history for a specific tree")
def get_tree_history(tree_id: str, db: Session = Depends(get_db)) -> list[dict]:
    tree = db.query(OliveTree).filter((OliveTree.id == tree_id) | (OliveTree.tree_code == tree_id)).first()
    if tree is None:
        raise HTTPException(status_code=404, detail="Olive tree not found.")
    rows = (
        db.query(DiseaseAnalysis)
        .filter(DiseaseAnalysis.tree_id == tree.id)
        .order_by(DiseaseAnalysis.created_at.desc())
        .all()
    )
    return [
        {
            "analysis_id": a.id,
            "tree_code": tree.tree_code,
            "predicted_class": a.predicted_class,
            "confidence_percent": a.confidence_percent,
            "estimated_severity": a.estimated_severity,
            "plant_part": a.plant_part,
            "is_demo_mode": a.is_demo_mode,
            "created_at": a.created_at.isoformat(),
        }
        for a in rows
    ]


def _tree_environment(db: Session, tree: OliveTree) -> dict:
    """Weather API at the farm + the soil PCB node placed between this tree and its 3 neighbours."""
    import json as _json

    from app.models.db_models import PcbNode
    from app.services.node_service import NodeService

    env: dict = {}
    weather, _ = NodeService.weather_summary(db, tree.farm_id)
    if weather:
        env.update(temperature_c=weather.temperature_c, humidity_pct=weather.humidity_pct, weather_risk=weather.risk_level)
    for node in db.query(PcbNode).filter(PcbNode.farm_id == tree.farm_id).all():
        if tree.id in _json.loads(node.tree_ids_json or "[]"):
            r = NodeService._latest(db, node.id)
            env["node_code"] = node.node_code
            if r:
                env.update(soil_moisture_pct=r.soil_moisture_pct, soil_temperature_c=r.soil_temperature_c,
                           is_simulated=r.is_simulated)
            break
    return env
