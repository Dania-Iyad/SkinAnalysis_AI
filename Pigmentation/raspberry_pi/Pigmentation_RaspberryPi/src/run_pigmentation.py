import json
import time
import argparse
import hashlib

from pathlib import Path

import numpy as np

from ai_edge_litert.interpreter import Interpreter

from pigmentation_preprocessing import (
    preprocess_file,
    preprocess_rgb
)

ROOT = Path(__file__).resolve().parents[1]

class PrimaryPigmentationRunner:

    def __init__(self, num_threads=1):

        self.config = json.loads(
            (
                ROOT / "config/deployment_config.json"
            ).read_text()
        )

        self.contract = json.loads(
            (
                ROOT / "config/Frozen_Inference_Contract.json"
            ).read_text()
        )

        primary = self.config["primary_model"]

        assert primary["status"] == "PRIMARY"

        model_path = ROOT / primary["path"]

        digest = hashlib.sha256(
            model_path.read_bytes()
        ).hexdigest()

        assert digest == primary["sha256"]

        self.interpreter = Interpreter(
            model_path=str(model_path),
            num_threads=num_threads
        )

        self.interpreter.allocate_tensors()

        inputs = self.interpreter.get_input_details()

        outputs = self.interpreter.get_output_details()

        assert len(inputs) == 1

        assert tuple(inputs[0]["shape"]) == (
            1, 224, 224, 3
        )

        assert inputs[0]["dtype"] == np.float32

        assert len(outputs) == 2

        assert all(
            row["dtype"] == np.float32
            for row in outputs
        )

        mapping = {
            tuple(row["shape"]): int(row["index"])
            for row in outputs
        }

        assert mapping == {
            (1, 1): 241,
            (1, 224, 224, 1): 237
        }

        self.input_index = int(inputs[0]["index"])

    def infer_tensor(self, tensor):

        assert tensor.shape == (1, 224, 224, 3)

        assert tensor.dtype == np.float32

        assert np.isfinite(tensor).all()

        assert tensor.min() >= 0

        assert tensor.max() <= 255

        self.interpreter.set_tensor(
            self.input_index,
            tensor
        )

        start = time.perf_counter()

        self.interpreter.invoke()

        inference_ms = (
            time.perf_counter() - start
        ) * 1000

        cls = self.interpreter.get_tensor(241)

        seg = self.interpreter.get_tensor(237)

        assert cls.shape == (1, 1)

        assert seg.shape == (1, 224, 224, 1)

        assert np.isfinite(cls).all()

        assert np.isfinite(seg).all()

        assert cls.min() >= -1e-6

        assert cls.max() <= 1 + 1e-6

        assert seg.min() >= -1e-6

        assert seg.max() <= 1 + 1e-6

        probability = float(cls[0, 0])

        mask = seg[0, :, :, 0]

        policy = self.contract["detection_policy"]

        measure = self.contract["measurement_policy"]

        foreground_pixels = int(
            np.count_nonzero(
                mask >= policy[
                    "segmentation_detection_threshold"
                ]
            )
        )

        detected = bool(
            probability >= policy[
                "classification_threshold"
            ]
            or
            foreground_pixels >= policy[
                "minimum_detection_pixels"
            ]
        )

        raw_mi = float(
            100 * np.mean(
                np.where(
                    mask >= measure["threshold"],
                    mask,
                    0.0
                ),
                dtype=np.float64
            )
        )

        gated_mi = (
            0.0
            if not detected
            else raw_mi
            if raw_mi > 0
            else None
        )

        return {
            "pigmentation_detected": None,
            "pigmentation_measure": None,
            "experimental": {
                "melasma_detected": detected,
                "classification_probability": probability,
                "pigmentation_index": gated_mi,
                "raw_pigmentation_index": raw_mi,
                "foreground_pixels": foreground_pixels,
                "measurement_type": measure["type"],
                "measurement_unit": measure["unit"],
                "measurement_version": measure["version"]
            },
            "model_version": "V4_Epoch06",
            "model_variant": "Float32",
            "runtime_backend": "LiteRT",
            "inference_ms": inference_ms,
            "measurement_validated": False,
            "longitudinal_comparison_validated": False,
            "clinically_validated": False,
            "production_approved": False
        }

    def analyze_file(self, path):

        start = time.perf_counter()

        tensor, quality = preprocess_file(path)

        preprocessing_ms = (
            time.perf_counter() - start
        ) * 1000

        result = self.infer_tensor(tensor)

        result["preprocessing_ms"] = preprocessing_ms

        result["quality"] = quality

        return result

    def analyze_rgb(self, rgb):

        tensor, quality = preprocess_rgb(rgb)

        result = self.infer_tensor(tensor)

        result["quality"] = quality

        return result

def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--image",
        required=True
    )

    args = parser.parse_args()

    runner = PrimaryPigmentationRunner()

    result = runner.analyze_file(args.image)

    print(
        json.dumps(
            result,
            indent=2,
            allow_nan=False
        )
    )

if __name__ == "__main__":

    main()
