"""Edge deployment & ONNX quantization benchmarking scaffold for Raspberry Pi / UAV Companion."""

from __future__ import annotations

import time
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


@dataclass
class EdgeBenchmarkReport:
    model_format: str
    model_size_mb: Optional[float]
    avg_inference_ms: Optional[float]
    peak_ram_mb: Optional[float]
    preprocessing_spec: str
    notes: str


def export_to_onnx_instructions() -> dict[str, str]:
    """Return standardized cloud-to-edge export pipeline steps keeping preprocessing identical."""
    return {
        "preprocessing": "RGB resize 224x224 (or 640x640 YOLO), scale /255.0, ImageNet mean=[0.485,0.456,0.406], std=[0.229,0.224,0.225]",
        "pytorch_to_onnx": "torch.onnx.export(model, dummy_input, 'oliveshield.onnx', opset_version=17, dynamic_axes={'input': {0: 'batch'}})",
        "int8_quantization": "onnxruntime.quantization.quantize_dynamic('oliveshield.onnx', 'oliveshield_int8.onnx', weight_type=QuantType.QUInt8)",
        "raspberry_pi_runtime": "Use onnxruntime ARM64 wheel on Raspberry Pi 5; verify post-quantization validation accuracy before field deployment.",
    }


class EdgeModelBenchmark:
    """Measure real ONNXRuntime inference latency and file size when an ONNX model is provided."""

    def benchmark_onnx(self, onnx_path: str, runs: int = 10) -> EdgeBenchmarkReport:
        path = Path(onnx_path)
        if not path.exists():
            return EdgeBenchmarkReport(
                model_format="onnx_unavailable",
                model_size_mb=None,
                avg_inference_ms=None,
                peak_ram_mb=None,
                preprocessing_spec=export_to_onnx_instructions()["preprocessing"],
                notes="No ONNX model weights mounted yet; benchmark skipped rather than fabricating metrics.",
            )

        size_mb = round(path.stat().st_size / (1024 * 1024), 2)
        try:
            import numpy as np
            import onnxruntime as ort

            sess = ort.InferenceSession(str(path), providers=["CPUExecutionProvider"])
            inp = sess.get_inputs()[0]
            shape = [d if isinstance(d, int) and d > 0 else 1 for d in inp.shape]
            dummy = np.zeros(shape, dtype=np.float32)

            start = time.perf_counter()
            for _ in range(runs):
                sess.run(None, {inp.name: dummy})
            elapsed_ms = ((time.perf_counter() - start) / runs) * 1000.0
            return EdgeBenchmarkReport(
                model_format="onnx_cpu",
                model_size_mb=size_mb,
                avg_inference_ms=round(elapsed_ms, 2),
                peak_ram_mb=None,
                preprocessing_spec=export_to_onnx_instructions()["preprocessing"],
                notes="Measured on host CPU; re-run on Raspberry Pi ARM64 and evaluate validation set accuracy after quantization.",
            )
        except ImportError:
            return EdgeBenchmarkReport(
                model_format="onnx_file_only",
                model_size_mb=size_mb,
                avg_inference_ms=None,
                peak_ram_mb=None,
                preprocessing_spec=export_to_onnx_instructions()["preprocessing"],
                notes="onnxruntime/numpy not installed in current environment; model size measured from disk.",
            )
