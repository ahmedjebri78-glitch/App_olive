"""Low-cost soil PCB nodes (one node between 4 olive trees)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.api_schemas import (
    NodeHistory,
    NodesOverview,
    PcbNodeCreate,
    PcbNodeOut,
    PcbNodeUpdate,
    PcbReadingPayload,
)
from app.services.node_service import NodeService

router = APIRouter(prefix="/nodes", tags=["Soil PCB nodes"])


@router.get("", response_model=NodesOverview, summary="All nodes of a farm with status, problems and weather")
def list_nodes(farm_id: str = Query(default="farm-sfax-01"), db: Session = Depends(get_db)) -> NodesOverview:
    return NodeService().overview(db, farm_id)


@router.post("", response_model=PcbNodeOut, status_code=201, summary="Place a node on the map (links the 4 nearest trees)")
def create_node(payload: PcbNodeCreate, db: Session = Depends(get_db)) -> PcbNodeOut:
    return NodeService().create(db, payload)


@router.put("/{node_id}", response_model=PcbNodeOut, summary="Rename, move or recalibrate a node")
def update_node(node_id: str, payload: PcbNodeUpdate, db: Session = Depends(get_db)) -> PcbNodeOut:
    return NodeService().update(db, node_id, payload)


@router.delete("/{node_id}", status_code=204, summary="Remove a node and its readings")
def delete_node(node_id: str, db: Session = Depends(get_db)) -> Response:
    NodeService().delete(db, node_id)
    return Response(status_code=204)


@router.get("/{node_id}/history", response_model=NodeHistory, summary="Readings of the last hours")
def node_history(node_id: str, hours: int = Query(default=48, ge=1, le=720), db: Session = Depends(get_db)) -> NodeHistory:
    return NodeService().history(db, node_id, hours)


@router.post("/readings", response_model=PcbNodeOut, summary="Reading sent by a PCB node or its LoRa gateway (raw ADC values)")
def post_reading(payload: PcbReadingPayload, db: Session = Depends(get_db)) -> PcbNodeOut:
    return NodeService().ingest(db, payload, is_simulated=False)


@router.post("/simulate", response_model=NodesOverview, summary="Demo readings for every node (marked simulated)")
def simulate(farm_id: str = Query(default="farm-sfax-01"), db: Session = Depends(get_db)) -> NodesOverview:
    return NodeService().simulate(db, farm_id)
