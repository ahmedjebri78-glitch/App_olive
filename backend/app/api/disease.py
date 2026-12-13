"""AI Disease Detection endpoints with image size/format validation and edge benchmark info."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.ai_models.edge_benchmark import EdgeModelBenchmark, export_to_onnx_instructions
from app.api.auth import get_optional_user
from app.config import get_settings
from app.database import get_db
from app.models.db_models import User
from app.schemas.api_schemas import DiseaseAnalysisResponse, PlantPart
from app.services.disease_service import DISEASE_CATALOG, DiseaseService

router = APIRouter(prefix="/disease", tags=["AI Disease Detection"])


@router.get("/catalog", summary="List supported olive disease classes")
def get_disease_catalog() -> dict:
    return {"classes": list(DISEASE_CATALOG.values()), "count": len(DISEASE_CATALOG)}


@router.get("/edge-benchmark", summary="Edge ONNX export pipeline and Raspberry Pi benchmark status")
def get_edge_benchmark() -> dict:
    settings = get_settings()
    report = EdgeModelBenchmark().benchmark_onnx(settings.model_weights_path)
    return {
        "pipeline": export_to_onnx_instructions(),
        "benchmark": {
            "model_format": report.model_format,
            "model_size_mb": report.model_size_mb,
            "avg_inference_ms": report.avg_inference_ms,
            "peak_ram_mb": report.peak_ram_mb,
            "preprocessing_spec": report.preprocessing_spec,
            "notes": report.notes,
        },
    }


@router.post("/analyze", response_model=DiseaseAnalysisResponse, summary="Analyze olive leaf, fruit, or branch image")
async def analyze_olive_image(
    file: Optional[UploadFile] = File(default=None, description="Olive leaf/fruit/branch photo"),
    farm_id: str = Form(default="farm-sfax-01"),
    tree_id: Optional[str] = Form(default=None),
    plant_part: PlantPart = Form(default="leaf"),
    latitude: Optional[float] = Form(default=None),
    longitude: Optional[float] = Form(default=None),
    farmer_observations: str = Form(default=""),
    demo_sample_key: Optional[str] = Form(default=None),
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_optional_user),
) -> DiseaseAnalysisResponse:
    settings = get_settings()
    if file is None and not demo_sample_key:
        raise HTTPException(status_code=400, detail="Provide an image file or a demo_sample_key.")

    image_bytes = b""
    filename = f"{demo_sample_key}.jpg"
    if file is not None:
        filename = file.filename or "upload.jpg"
        ext = Path(filename).suffix.lower()
        if ext and ext not in settings.allowed_image_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported image format '{ext}'. Allowed: {', '.join(settings.allowed_image_extensions)}",
            )
        image_bytes = await file.read()
        max_bytes = settings.max_image_size_mb * 1024 * 1024
        if len(image_bytes) > max_bytes:
            raise HTTPException(
                status_code=413,
                detail=f"Image exceeds {settings.max_image_size_mb} MB limit.",
            )

    return DiseaseService().analyze_image(
        db,
        image_bytes=image_bytes,
        filename=filename,
        farm_id=farm_id,
        plant_part=plant_part,
        tree_id=tree_id,
        user_id=user.id if user else None,
        latitude=latitude,
        longitude=longitude,
        farmer_observations=farmer_observations,
        demo_sample_key=demo_sample_key,
    )
