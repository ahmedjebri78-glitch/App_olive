"""Ultralytics YOLO (v8 / v11) runner for the Senya scan.

Works with classification weights (yolov8n-cls / yolo11n-cls: `result.probs`) and, as a
fallback, detection weights (`result.boxes`). Accepts `.pt` and exported `.onnx` files.
The model is loaded once per process and reused.
"""

from __future__ import annotations

import io
import json
import logging
import re
from functools import lru_cache
from typing import Any

logger = logging.getLogger(__name__)

# Keyword → Senya disease key. Matched against the normalised YOLO class name.
KEYWORDS: list[tuple[str, str]] = [
    ("peacock", "peacock_spot"),
    ("paon", "peacock_spot"),
    ("spilocaea", "peacock_spot"),
    ("cycloconium", "peacock_spot"),
    ("venturia", "peacock_spot"),
    ("anthrac", "anthracnose"),
    ("colletotrichum", "anthracnose"),
    ("gloeosporium", "anthracnose"),
    ("cercosp", "cercosporiosis"),
    ("plomb", "cercosporiosis"),
    ("lead", "cercosporiosis"),
    ("knot", "olive_knot"),
    ("tubercul", "olive_knot"),
    ("savastanoi", "olive_knot"),
    ("gall", "olive_knot"),
    ("scale", "black_scale"),
    ("saissetia", "black_scale"),
    ("cochenille", "black_scale"),
    ("psyll", "olive_psyllid"),
    ("euphyllura", "olive_psyllid"),
    # Arabic class names (e.g. a model trained with Arabic labels)
    ("طاووس", "peacock_spot"),
    ("انثراكنوز", "anthracnose"),
    ("أنثراكنوز", "anthracnose"),
    ("سركوسبور", "cercosporiosis"),
    ("تدرن", "olive_knot"),
    ("القشرية", "black_scale"),
    ("بسيلا", "olive_psyllid"),
    ("سليم", "healthy_leaf"),
    ("healthy", "healthy_leaf"),
    ("sain", "healthy_leaf"),
    ("normal", "healthy_leaf"),
    ("good", "healthy_leaf"),
]


def _normalise(name: str) -> str:
    # Keep letters of any script (Arabic class names), turn everything else into "_".
    return re.sub(r"[\W_]+", "_", name.lower()).strip("_")


def map_class(name: str, explicit: dict[str, str]) -> str:
    """Map a YOLO class name to a supported disease key; anything unknown → other_unknown."""
    norm = _normalise(name)
    for k, v in explicit.items():
        if _normalise(k) == norm:
            return v
    for kw, key in KEYWORDS:
        if kw in norm:
            return key
    return "other_unknown"


def parse_class_map(raw: str) -> dict[str, str]:
    if not raw.strip():
        return {}
    try:
        data = json.loads(raw)
        return {str(k): str(v) for k, v in data.items()} if isinstance(data, dict) else {}
    except json.JSONDecodeError:
        logger.warning("MODEL_CLASS_MAP is not valid JSON; ignoring it.")
        return {}


@lru_cache(maxsize=2)
def _load(weights_path: str):
    from ultralytics import YOLO  # imported lazily: optional dependency

    model = YOLO(weights_path)
    logger.info("YOLO model loaded from %s (task=%s, %d classes)", weights_path, model.task, len(model.names))
    return model


def predict(weights_path: str, image_bytes: bytes) -> dict[str, Any]:
    """Run the model on one image.

    Returns {"top": [(class_name, prob_percent), ...] best first, "regions": [...], "task": str}.
    """
    from PIL import Image

    model = _load(weights_path)
    with Image.open(io.BytesIO(image_bytes)) as img:
        rgb = img.convert("RGB")
        result = model.predict(rgb, verbose=False)[0]

    names: dict[int, str] = result.names
    if getattr(result, "probs", None) is not None:
        probs = result.probs.data.tolist()
        ranked = sorted(range(len(probs)), key=lambda i: probs[i], reverse=True)[:3]
        return {"task": "classify", "top": [(names[i], probs[i] * 100.0) for i in ranked], "regions": []}

    boxes = getattr(result, "boxes", None)
    if boxes is None or len(boxes) == 0:
        return {"task": "detect", "top": [], "regions": []}

    # Detection model: best confidence per class, plus every box as an affected region.
    best: dict[str, float] = {}
    regions = []
    for cls, conf, xywhn in zip(boxes.cls.tolist(), boxes.conf.tolist(), boxes.xywhn.tolist()):
        name = names[int(cls)]
        best[name] = max(best.get(name, 0.0), conf * 100.0)
        cx, cy, w, h = xywhn
        regions.append(
            {
                "label": name,
                "x": max(0.0, cx - w / 2),
                "y": max(0.0, cy - h / 2),
                "width": max(min(w, 1.0), 0.01),
                "height": max(min(h, 1.0), 0.01),
                "intensity": round(conf, 3),
            }
        )
    top = sorted(best.items(), key=lambda kv: kv[1], reverse=True)[:3]
    return {"task": "detect", "top": top, "regions": regions}
