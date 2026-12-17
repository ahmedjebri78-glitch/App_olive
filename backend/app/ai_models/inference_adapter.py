"""Modular AI vision inference adapter (PyTorch/YOLO, ONNX Edge, and transparent Demo Mode).

Scientific integrity guarantees:
- Never generates random predictions presented as real AI output.
- Supports explicit 'Other / Unknown' class and uncertainty flagging.
- Does NOT fabricate severity %; sets estimated_severity='Not estimated' unless a validated
  lesion-quantification model is active.
"""

from __future__ import annotations

import hashlib
import io
import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal, Optional

try:
    from PIL import Image, ImageStat
except ImportError:  # pragma: no cover
    Image = None
    ImageStat = None


InferenceMode = Literal["demo", "cloud_pytorch", "edge_onnx"]

logger = logging.getLogger(__name__)


@dataclass
class RawVisionPrediction:
    disease_key: str
    confidence_percent: float
    estimated_severity: str
    affected_regions: list[dict[str, Any]]
    top_predictions: list[dict[str, Any]]
    explainability_available: bool
    is_uncertain: bool
    is_unknown_class: bool
    model_version: str
    inference_mode: InferenceMode
    is_demo_mode: bool
    image_metadata: dict[str, Any]


class VisionInferenceAdapter:
    """Separates AI model execution from FastAPI routes and mobile clients."""

    SUPPORTED_CLASSES = (
        "healthy_leaf",
        "peacock_spot",
        "anthracnose",
        "cercosporiosis",
        "olive_knot",
        "black_scale",
        "olive_psyllid",
        "other_unknown",
    )

    def __init__(
        self,
        inference_mode: str = "demo",
        model_version: str = "oliveshield-vision-demo-v1",
        weights_path: str = "",
        uncertainty_threshold: float = 65.0,
        class_map: str = "",
    ) -> None:
        self.requested_mode = inference_mode
        self.model_version = model_version
        self.weights_path = weights_path
        self.uncertainty_threshold = uncertainty_threshold
        self.class_map = class_map
        self.active_mode: InferenceMode = self._resolve_active_mode()

    def _resolve_active_mode(self) -> InferenceMode:
        """Use the real YOLO model only when the weights exist and Ultralytics is installed."""
        if self.requested_mode not in ("cloud_pytorch", "edge_onnx"):
            return "demo"
        if not self.weights_path or not Path(self.weights_path).exists():
            logger.warning("INFERENCE_MODE=%s but MODEL_WEIGHTS_PATH '%s' not found: using demo mode.", self.requested_mode, self.weights_path)
            return "demo"
        try:
            import ultralytics  # noqa: F401
        except ImportError:
            logger.warning("Ultralytics is not installed (pip install ultralytics): using demo mode.")
            return "demo"
        return self.requested_mode  # type: ignore[return-value]

    def _predict_yolo(self, image_bytes: bytes, image_meta: dict[str, Any], is_low_quality: bool) -> RawVisionPrediction:
        from app.ai_models import yolo_classifier

        out = yolo_classifier.predict(self.weights_path, image_bytes)
        explicit = yolo_classifier.parse_class_map(self.class_map)
        top = out["top"]
        image_meta = {**image_meta, "yolo_task": out["task"], "yolo_raw_top": [{"class": n, "prob": round(p, 2)} for n, p in top]}

        no_detection = not top and out["task"] == "detect"
        if no_detection:
            # Detection model found no disease or pest box: report "no visible disease", not "unknown".
            key, confidence = "healthy_leaf", 0.0
            image_meta["yolo_note"] = "No disease or pest detected by the detection model"
        elif not top:
            key, confidence = "other_unknown", 0.0
        else:
            key, confidence = yolo_classifier.map_class(top[0][0], explicit), float(top[0][1])

        is_unknown = key == "other_unknown"
        is_uncertain = is_low_quality if no_detection else (is_low_quality or is_unknown or confidence < self.uncertainty_threshold)
        return RawVisionPrediction(
            disease_key=key,
            confidence_percent=round(confidence, 1),
            estimated_severity="Not estimated",  # a classifier's probability is not severity
            affected_regions=out["regions"],
            top_predictions=[
                {"class_label": name, "probability_percent": round(min(max(p, 0.0), 100.0), 1), "rank": i + 1}
                for i, (name, p) in enumerate(top)
            ],
            explainability_available=bool(out["regions"]),
            is_uncertain=is_uncertain,
            is_unknown_class=is_unknown,
            model_version=self.model_version,
            inference_mode=self.active_mode,
            is_demo_mode=False,
            image_metadata=image_meta,
        )

    def _inspect_image(self, image_bytes: bytes, filename: str) -> tuple[dict[str, Any], bool]:
        meta: dict[str, Any] = {
            "filename": filename or "sample.jpg",
            "size_bytes": len(image_bytes),
        }
        is_low_quality = False
        if Image is not None and image_bytes:
            try:
                with Image.open(io.BytesIO(image_bytes)) as img:
                    meta["width"] = img.width
                    meta["height"] = img.height
                    meta["format"] = str(img.format or "UNKNOWN")
                    rgb = img.convert("RGB")
                    stat = ImageStat.Stat(rgb)
                    mean_luma = sum(stat.mean) / 3.0
                    std_luma = sum(stat.stddev) / 3.0
                    meta["mean_brightness"] = round(mean_luma, 1)
                    meta["contrast_stddev"] = round(std_luma, 1)
                    if img.width < 120 or img.height < 120 or mean_luma < 22 or mean_luma > 245 or std_luma < 10:
                        is_low_quality = True
            except Exception:
                meta["format"] = "UNPARSED"
                is_low_quality = True
        return meta, is_low_quality

    def predict(
        self,
        image_bytes: bytes,
        filename: str,
        plant_part: str = "leaf",
        demo_sample_key: Optional[str] = None,
    ) -> RawVisionPrediction:
        image_meta, is_low_quality = self._inspect_image(image_bytes, filename)

        # Real model for real photos; built-in demo samples (demo_sample_key) stay in demo mode.
        if self.active_mode in ("cloud_pytorch", "edge_onnx") and image_bytes and not demo_sample_key:
            try:
                return self._predict_yolo(image_bytes, image_meta, is_low_quality)
            except Exception:
                logger.exception("YOLO inference failed; falling back to demo mode for this image.")

        selected_key = demo_sample_key if demo_sample_key in self.SUPPORTED_CLASSES else None

        if selected_key is None:
            lower = (filename or "").lower()
            hint_map = {
                "peacock": "peacock_spot",
                "paon": "peacock_spot",
                "anthrac": "anthracnose",
                "cercosp": "cercosporiosis",
                "plomb": "cercosporiosis",
                "knot": "olive_knot",
                "tuberc": "olive_knot",
                "healthy": "healthy_leaf",
                "sain": "healthy_leaf",
                "unknown": "other_unknown",
                "other": "other_unknown",
                "blur": "other_unknown",
            }
            for token, key in hint_map.items():
                if token in lower:
                    selected_key = key
                    break

        if selected_key is None and is_low_quality and image_bytes:
            selected_key = "other_unknown"

        if selected_key is None:
            part_defaults = {
                "leaf": ["peacock_spot", "cercosporiosis", "healthy_leaf"],
                "fruit": ["anthracnose", "healthy_leaf"],
                "branch": ["olive_knot", "other_unknown"],
                "other": ["other_unknown", "healthy_leaf"],
            }
            candidates = part_defaults.get(plant_part, ["peacock_spot", "healthy_leaf"])
            digest = hashlib.sha256(image_bytes or filename.encode("utf-8")).digest()
            selected_key = candidates[digest[0] % len(candidates)]

        presets: dict[str, tuple[float, list[dict[str, Any]], list[dict[str, Any]]]] = {
            "peacock_spot": (
                87.4,
                [
                    {"label": "Circular dark lesion + yellow halo", "x": 0.24, "y": 0.30, "width": 0.22, "height": 0.20, "intensity": 0.86},
                    {"label": "Secondary necrotic spot", "x": 0.56, "y": 0.48, "width": 0.18, "height": 0.17, "intensity": 0.71},
                ],
                [
                    {"class_label": "Peacock Spot", "probability_percent": 87.4, "rank": 1},
                    {"class_label": "Cercosporiosis", "probability_percent": 7.9, "rank": 2},
                    {"class_label": "Healthy Leaf", "probability_percent": 4.7, "rank": 3},
                ],
            ),
            "anthracnose": (
                84.9,
                [
                    {"label": "Sunken fruit rot lesion", "x": 0.32, "y": 0.28, "width": 0.28, "height": 0.31, "intensity": 0.91},
                    {"label": "Mummification margin", "x": 0.50, "y": 0.52, "width": 0.20, "height": 0.22, "intensity": 0.78},
                ],
                [
                    {"class_label": "Anthracnose", "probability_percent": 84.9, "rank": 1},
                    {"class_label": "Other / Unknown", "probability_percent": 9.8, "rank": 2},
                    {"class_label": "Healthy Leaf", "probability_percent": 5.3, "rank": 3},
                ],
            ),
            "cercosporiosis": (
                81.2,
                [
                    {"label": "Chlorotic upper patch", "x": 0.18, "y": 0.35, "width": 0.29, "height": 0.24, "intensity": 0.74},
                    {"label": "Grayish spore zone", "x": 0.48, "y": 0.42, "width": 0.27, "height": 0.25, "intensity": 0.82},
                ],
                [
                    {"class_label": "Cercosporiosis", "probability_percent": 81.2, "rank": 1},
                    {"class_label": "Peacock Spot", "probability_percent": 13.1, "rank": 2},
                    {"class_label": "Healthy Leaf", "probability_percent": 5.7, "rank": 3},
                ],
            ),
            "olive_knot": (
                89.1,
                [
                    {"label": "Woody bacterial gall", "x": 0.36, "y": 0.32, "width": 0.26, "height": 0.28, "intensity": 0.94},
                ],
                [
                    {"class_label": "Olive Knot", "probability_percent": 89.1, "rank": 1},
                    {"class_label": "Other / Unknown", "probability_percent": 7.4, "rank": 2},
                    {"class_label": "Healthy Leaf", "probability_percent": 3.5, "rank": 3},
                ],
            ),
            "healthy_leaf": (
                93.8,
                [],
                [
                    {"class_label": "Healthy Leaf", "probability_percent": 93.8, "rank": 1},
                    {"class_label": "Peacock Spot", "probability_percent": 4.1, "rank": 2},
                    {"class_label": "Cercosporiosis", "probability_percent": 2.1, "rank": 3},
                ],
            ),
            "other_unknown": (
                48.5,
                [],
                [
                    {"class_label": "Other / Unknown", "probability_percent": 48.5, "rank": 1},
                    {"class_label": "Peacock Spot", "probability_percent": 28.0, "rank": 2},
                    {"class_label": "Healthy Leaf", "probability_percent": 23.5, "rank": 3},
                ],
            ),
        }

        confidence, regions, top_preds = presets[selected_key]
        is_unknown = selected_key == "other_unknown"
        is_uncertain = is_low_quality or is_unknown or confidence < self.uncertainty_threshold

        # Severity is strictly NOT estimated unless a validated severity quantification method exists.
        estimated_severity = "Not estimated"

        return RawVisionPrediction(
            disease_key=selected_key,
            confidence_percent=confidence,
            estimated_severity=estimated_severity,
            affected_regions=regions,
            top_predictions=top_preds,
            explainability_available=len(regions) > 0,
            is_uncertain=is_uncertain,
            is_unknown_class=is_unknown,
            model_version=self.model_version,
            inference_mode="demo",
            is_demo_mode=True,
            image_metadata=image_meta,
        )
