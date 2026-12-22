"""Smart Mirror Acne standalone experimental inference runtime."""

from pathlib import Path
from threading import Lock
import hashlib
import json
import time
import numpy as np

from .preprocessing import (
    preprocess_file,
    preprocess_rgb,
    preprocess_bgr
)

from . import postprocessing as pp


PACKAGE_ROOT = Path(__file__).resolve().parents[1]


class InferenceError(RuntimeError):
    """Raised when valid inference cannot be completed."""


def file_sha256(path):
    h = hashlib.sha256()

    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)

    return h.hexdigest()


class AcneInference:

    def __init__(
        self,
        package_root=None,
        num_threads=1,
        backend="litert"
    ):

        self.root = (
            Path(package_root).resolve()
            if package_root is not None
            else PACKAGE_ROOT
        )

        if (
            isinstance(num_threads, bool)
            or not isinstance(num_threads, int)
            or num_threads not in (1, 2, 4)
        ):
            raise ValueError(
                "num_threads must be 1, 2 or 4."
            )

        if backend == "litert":

            from ai_edge_litert.interpreter import Interpreter

        elif backend == "tensorflow_test":

            # Explicit development-only backend.
            # Never selected automatically on Raspberry Pi.

            import tensorflow as tf
            Interpreter = tf.lite.Interpreter

        else:
            raise ValueError("Unsupported runtime backend.")

        self.backend = backend
        self.num_threads = num_threads
        self.lock = Lock()

        with open(
            self.root / "Config/Selected_Deployment_Config.json",
            encoding="utf-8"
        ) as f:
            self.config = json.load(f)

        self.model_path = self.root / self.config["model_file"]

        if file_sha256(self.model_path) != self.config["model_sha256"]:
            raise InferenceError("Model SHA256 mismatch.")

        policy = self.config["postprocessing"]

        self.detection_threshold = float(
            policy["detection_threshold"]
        )

        self.counting_threshold = float(
            policy["counting_threshold"]
        )

        self.nms_iou_threshold = float(
            policy["nms_iou_threshold"]
        )

        if (
            self.detection_threshold != 0.50
            or self.counting_threshold != 0.61
            or self.nms_iou_threshold != 0.10
            or policy["fallback_enabled"] is not True
        ):
            raise InferenceError(
                "Frozen postprocessing configuration mismatch."
            )

        self.interpreter = Interpreter(
            model_path=str(self.model_path),
            num_threads=num_threads
        )

        self.interpreter.allocate_tensors()

        inputs = self.interpreter.get_input_details()
        outputs = self.interpreter.get_output_details()

        if len(inputs) != 1 or len(outputs) != 2:
            raise InferenceError("Unexpected model tensor count.")

        self.input_detail = inputs[0]

        if (
            tuple(self.input_detail["shape"]) != (1, 416, 416, 3)
            or self.input_detail["dtype"] != np.float32
        ):
            raise InferenceError("Unexpected model input.")

        output_map = {
            tuple(d["shape"]): d
            for d in outputs
        }

        if set(output_map) != {
            (1, 3549, 1),
            (1, 3549, 4)
        }:
            raise InferenceError("Unexpected model output shapes.")

        self.logit_detail = output_map[(1, 3549, 1)]
        self.reg_detail = output_map[(1, 3549, 4)]

        for name, detail in [
            ("acne_logits", self.logit_detail),
            ("box_regression", self.reg_detail)
        ]:

            expected = self.config["raw_outputs"][name]

            if (
                detail["dtype"] != np.float32
                or int(detail["index"]) != expected["tensor_index"]
            ):
                raise InferenceError(
                    f"Output tensor mismatch: {name}"
                )

    def predict_raw(self, tensor):

        if (
            not isinstance(tensor, np.ndarray)
            or tensor.shape != (1, 416, 416, 3)
            or tensor.dtype != np.float32
            or not np.isfinite(tensor).all()
            or tensor.min() < 0
            or tensor.max() > 255
        ):
            raise InferenceError("Invalid model-ready tensor.")

        # Reuse one interpreter safely.
        with self.lock:

            self.interpreter.set_tensor(
                self.input_detail["index"],
                tensor
            )

            self.interpreter.invoke()

            logits = self.interpreter.get_tensor(
                self.logit_detail["index"]
            )[0]

            regression = self.interpreter.get_tensor(
                self.reg_detail["index"]
            )[0]

        if (
            not np.isfinite(logits).all()
            or not np.isfinite(regression).all()
        ):
            raise InferenceError("Non-finite model outputs.")

        return logits, regression

    def postprocess_raw(self, logits, regression):

        logits = np.asarray(logits, dtype=np.float32)
        regression = np.asarray(regression, dtype=np.float32)

        if (
            logits.shape != (3549, 1)
            or regression.shape != (3549, 4)
            or not np.isfinite(logits).all()
            or not np.isfinite(regression).all()
        ):
            raise InferenceError("Invalid raw predictions.")

        detections = pp.postprocess(
            logits,
            regression,
            confidence_threshold=self.detection_threshold,
            nms_iou_threshold=self.nms_iou_threshold
        )

        boxes = np.asarray(
            detections["boxes"],
            dtype=np.float32
        ).reshape(-1, 4)

        scores = np.asarray(
            detections["scores"],
            dtype=np.float32
        ).reshape(-1)

        if len(boxes) != len(scores):
            raise InferenceError("Invalid detection alignment.")

        if not (
            np.isfinite(boxes).all()
            and np.isfinite(scores).all()
        ):
            raise InferenceError("Invalid detections.")

        selected = scores >= self.counting_threshold

        fallback = False

        if len(boxes) and not selected.any():

            selected[int(np.argmax(scores))] = True
            fallback = True

        boxes = boxes[selected]
        scores = scores[selected]

        return {
            "presence": bool(len(boxes)),
            "count": int(len(boxes)),
            "boxes": boxes,
            "scores": scores,
            "fallback": fallback
        }

    def result_from_detections(self, detections, metadata):

        result = pp.to_acne_result(
            {
                "boxes": detections["boxes"],
                "scores": detections["scores"]
            },
            original_width=metadata["original_width"],
            original_height=metadata["original_height"]
        )

        # Normalize NumPy values into JSON-compatible types.

        locations = np.asarray(
            result["acne_locations"],
            dtype=np.float64
        ).reshape(-1, 4)

        width = metadata["original_width"]
        height = metadata["original_height"]

        if not np.isfinite(locations).all():
            raise InferenceError("Invalid output coordinates.")

        if len(locations):

            if (
                np.any(locations[:, 0] < 0)
                or np.any(locations[:, 1] < 0)
                or np.any(locations[:, 2] > width)
                or np.any(locations[:, 3] > height)
                or np.any(locations[:, 2] <= locations[:, 0])
                or np.any(locations[:, 3] <= locations[:, 1])
            ):
                raise InferenceError("Invalid bounding boxes.")

        result = {
            "acne_detected": bool(result["acne_detected"]),
            "acne_measure": int(result["acne_measure"]),
            "acne_locations": locations.tolist()
        }

        if (
            result["acne_measure"] != len(result["acne_locations"])
            or result["acne_detected"] != (
                result["acne_measure"] > 0
            )
            or result["acne_measure"] != detections["count"]
        ):
            raise InferenceError("Inconsistent application result.")

        json.dumps(result, allow_nan=False)

        return result

    def analyze_tensor(self, tensor, metadata):

        logits, regression = self.predict_raw(tensor)

        detections = self.postprocess_raw(
            logits,
            regression
        )

        return self.result_from_detections(
            detections,
            metadata
        )

    def analyze_file(self, image_path):

        tensor, metadata = preprocess_file(image_path)

        return self.analyze_tensor(tensor, metadata)

    def analyze_rgb(self, image):

        tensor, metadata = preprocess_rgb(image)

        return self.analyze_tensor(tensor, metadata)

    def analyze_bgr(self, image):

        tensor, metadata = preprocess_bgr(image)

        return self.analyze_tensor(tensor, metadata)

    def analyze_file_profiled(self, image_path):

        # Engineering diagnostics only.
        # Timing is separate from the application result.

        start = time.perf_counter_ns()

        tensor, metadata = preprocess_file(image_path)

        after_pre = time.perf_counter_ns()

        logits, regression = self.predict_raw(tensor)

        after_inference = time.perf_counter_ns()

        detections = self.postprocess_raw(logits, regression)

        result = self.result_from_detections(
            detections,
            metadata
        )

        end = time.perf_counter_ns()

        timings = {
            "preprocessing_ms": (after_pre - start) / 1e6,
            "inference_ms": (
                after_inference - after_pre
            ) / 1e6,
            "postprocessing_ms": (
                end - after_inference
            ) / 1e6,
            "end_to_end_ms": (end - start) / 1e6
        }

        return result, timings
