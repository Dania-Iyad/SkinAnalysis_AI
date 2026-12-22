"""
Smart Mirror AI — Pigmentation Deployment Inference

Primary model:
    Pigmentation_V4_Epoch06_Float32.tflite

Deployment:
    Raspberry Pi 4
    ARM64 / aarch64
    Python 3.13
    LiteRT 2.4.0
    CPU

TensorFlow is NOT required by this deployment module.

Scope:
    Melasma-focused experimental detection and numerical index.
"""

import json
import time
import hashlib
import threading

from pathlib import Path

import numpy as np

from pigmentation_preprocessing import (
    preprocess_file,
    preprocess_rgb,
    preprocess_camera_frame
)


MODEL_SHA256 = (
    "ffeaa803bcb8b6d0743a146b4ef8eed3ff5f8242365de20a48c797f8cff2ee9a"
)

CONFIG_SHA256 = (
    "0ee264836db986749f5813d6a4f09c6424c95fae824c36146ee69ca879437af4"
)

CONTRACT_FILE_SHA256 = "2bd007b52e30c86036d0161b2f5d7a79bb8af904b2e155a571576985a4a4ce5a"

PREPROCESSING_SHA256 = (
    "21e996713edcc55722b6e3e6f900776a0a8429e0c2ecd96e17a18a51e8f13807"
)


def sha256_file(path):

    h = hashlib.sha256()

    with open(path, "rb") as f:

        for block in iter(
            lambda: f.read(1024**2), b""
        ):
            h.update(block)

    return h.hexdigest()


def postprocess(classification, segmentation):

    if not isinstance(classification, np.ndarray):
        raise TypeError("Classification must be ndarray")

    if not isinstance(segmentation, np.ndarray):
        raise TypeError("Segmentation must be ndarray")

    if classification.shape != (1, 1):
        raise ValueError("Invalid classification shape")

    if segmentation.shape != (1, 224, 224, 1):
        raise ValueError("Invalid segmentation shape")

    if classification.dtype != np.float32:
        raise TypeError("Invalid classification dtype")

    if segmentation.dtype != np.float32:
        raise TypeError("Invalid segmentation dtype")

    if not np.isfinite(classification).all():
        raise ValueError("Non-finite classification")

    if not np.isfinite(segmentation).all():
        raise ValueError("Non-finite segmentation")

    # Existing numerical tolerance from CELL 80.
    tolerance = 1e-6

    for array in (classification, segmentation):

        if (
            float(array.min()) < -tolerance
            or float(array.max()) > 1 + tolerance
        ):
            raise ValueError("Probability outside valid range")

    probability = float(classification[0, 0])

    probability_map = segmentation[0, :, :, 0]

    # Frozen detection policy.
    foreground_pixels = int(
        np.count_nonzero(
            probability_map >= 0.85
        )
    )

    detected = bool(
        probability >= 0.95
        or foreground_pixels >= 100
    )

    # Frozen experimental MI formula.
    raw_mi = float(
        100 * np.mean(
            np.where(
                probability_map >= 0.10,
                probability_map,
                0.0
            ),
            dtype=np.float64
        )
    )

    if not detected:

        gated_mi = 0.0

    elif raw_mi > 0:

        gated_mi = raw_mi

    else:

        gated_mi = None

    return {
        "detected": detected,
        "classification_probability": probability,
        "foreground_pixels": foreground_pixels,
        "raw_mi": raw_mi,
        "gated_mi": gated_mi,
        "segmentation": probability_map
    }


class PigmentationInference:

    def __init__(
        self,
        model_path,
        contract_path,
        num_threads=1,
        interpreter_factory=None
    ):

        self.model_path = Path(model_path)

        self.contract_path = Path(contract_path)

        if sha256_file(self.model_path) != MODEL_SHA256:

            raise RuntimeError("Model SHA256 mismatch")

        if (
            sha256_file(self.contract_path)
            != CONTRACT_FILE_SHA256
        ):

            raise RuntimeError("Contract file SHA256 mismatch")

        prep_path = (
            Path(__file__).resolve().parent
            / "pigmentation_preprocessing.py"
        )

        if sha256_file(prep_path) != PREPROCESSING_SHA256:

            raise RuntimeError("Preprocessing SHA256 mismatch")

        self.contract = json.loads(
            self.contract_path.read_text(
                encoding="utf-8"
            )
        )

        self._validate_contract()

        if type(num_threads) is not int or num_threads < 1:

            raise ValueError("Invalid thread count")

        self.num_threads = num_threads

        if interpreter_factory is None:

            # Official deployment runtime.
            from ai_edge_litert.interpreter import Interpreter

            interpreter_factory = Interpreter

            self.runtime_backend = "LiteRT"

        else:

            # Used exclusively for controlled test injection.
            self.runtime_backend = "Injected_Test_Interpreter"

        self.interpreter = interpreter_factory(
            model_path=str(self.model_path),
            num_threads=num_threads
        )

        self.interpreter.allocate_tensors()

        self.lock = threading.Lock()

        self._validate_tensor_mapping()


    def _validate_contract(self):

        c = self.contract

        expected = {
            "model_version": "V4_Epoch06",
            "configuration_id": "MELASMA_V4_E06_EXP_V1",
            "configuration_sha256": CONFIG_SHA256
        }

        for key, value in expected.items():

            if c.get(key) != value:

                raise RuntimeError(
                    f"Contract mismatch: {key}"
                )

        input_expected = {
            "image_scope": "whole_face",
            "color_space": "RGB",
            "shape": [1, 224, 224, 3],
            "dtype": "float32",
            "pixel_range": [0, 255],
            "resize": "direct_bilinear",
            "antialias": False,
            "external_normalization": False,
            "internal_preprocessing_preserved": True,
            "padding": False,
            "clahe": False
        }

        for key, value in input_expected.items():

            if c["input"].get(key) != value:

                raise RuntimeError(
                    f"Input contract mismatch: {key}"
                )

        detection_expected = {
            "rule": "OR",
            "classification_threshold": 0.95,
            "segmentation_detection_threshold": 0.85,
            "minimum_detection_pixels": 100
        }

        for key, value in detection_expected.items():

            if c["detection_policy"].get(key) != value:

                raise RuntimeError(
                    f"Detection contract mismatch: {key}"
                )

        measurement_expected = {
            "type": "thresholded_soft_melasma_index",
            "unit": "index_0_100",
            "version": "1.0-experimental",
            "threshold": 0.10,
            "denominator_pixels": 50176,
            "denominator_type": "full_resized_input",
            "negative_detection_value": 0.0,
            "invalid_measurement_value": None,
            "measurement_validated": False,
            "longitudinal_comparison_validated": False,
            "clinically_validated": False,
            "is_validated_facial_skin_percentage": False
        }

        for key, value in measurement_expected.items():

            if c["measurement_policy"].get(key) != value:

                raise RuntimeError(
                    f"Measurement contract mismatch: {key}"
                )


    def _validate_tensor_mapping(self):

        inputs = self.interpreter.get_input_details()

        outputs = self.interpreter.get_output_details()

        if len(inputs) != 1:

            raise RuntimeError("Unexpected input count")

        if len(outputs) != 2:

            raise RuntimeError("Unexpected output count")

        input_detail = inputs[0]

        if tuple(input_detail["shape"]) != (1, 224, 224, 3):

            raise RuntimeError("Unexpected input shape")

        if input_detail["dtype"] != np.float32:

            raise RuntimeError("Unexpected input dtype")

        self.input_index = int(input_detail["index"])

        classification = [
            item for item in outputs
            if tuple(item["shape"]) == (1, 1)
        ]

        segmentation = [
            item for item in outputs
            if tuple(item["shape"]) == (1, 224, 224, 1)
        ]

        if len(classification) != 1 or len(segmentation) != 1:

            raise RuntimeError("Ambiguous output mapping")

        self.classification_index = int(
            classification[0]["index"]
        )

        self.segmentation_index = int(
            segmentation[0]["index"]
        )

        self.output_mapping = {
            "classification": self.classification_index,
            "segmentation": self.segmentation_index
        }

        if self.output_mapping != {
            "classification": 241,
            "segmentation": 237
        }:

            raise RuntimeError("Frozen output mapping changed")

        for output in outputs:

            if output["dtype"] != np.float32:

                raise RuntimeError("Unexpected output dtype")


    def infer_tensor(self, tensor):

        if not isinstance(tensor, np.ndarray):

            raise TypeError("Input must be ndarray")

        if tensor.shape != (1, 224, 224, 3):

            raise ValueError("Invalid input shape")

        if tensor.dtype != np.float32:

            raise TypeError("Invalid input dtype")

        if not np.isfinite(tensor).all():

            raise ValueError("Non-finite input")

        if float(tensor.min()) < 0 or float(tensor.max()) > 255:

            raise ValueError("Invalid input pixel range")

        tensor = np.ascontiguousarray(tensor)

        with self.lock:

            start = time.perf_counter()

            self.interpreter.set_tensor(
                self.input_index,
                tensor
            )

            self.interpreter.invoke()

            classification = self.interpreter.get_tensor(
                self.classification_index
            )

            segmentation = self.interpreter.get_tensor(
                self.segmentation_index
            )

            inference_ms = (
                time.perf_counter() - start
            ) * 1000

        result = postprocess(
            classification,
            segmentation
        )

        result["inference_ms"] = float(inference_ms)

        return result


    def _structured_result(
        self,
        prediction,
        quality,
        preprocessing_ms
    ):

        return {
            "status": "experimental_unvalidated_capture",

            "model_version": "V4_Epoch06",
            "model_variant": "Float32",
            "model_scope": "melasma_focused",

            "configuration_id": self.contract[
                "configuration_id"
            ],

            # Validated production results are unavailable.
            "pigmentation_detected": None,
            "pigmentation_measure": None,

            "measurement_type": self.contract[
                "measurement_policy"
            ]["type"],

            "measurement_unit": self.contract[
                "measurement_policy"
            ]["unit"],

            "measurement_version": self.contract[
                "measurement_policy"
            ]["version"],

            "measurement_validated": False,
            "longitudinal_comparison_validated": False,
            "clinically_validated": False,
            "capture_quality_validated": False,
            "whole_face_verified": False,
            "production_approved": False,

            "experimental_prediction": {
                "pigmentation_detected": prediction[
                    "detected"
                ],
                "pigmentation_measure": prediction[
                    "gated_mi"
                ]
            },

            "diagnostics": {
                "classification_probability": prediction[
                    "classification_probability"
                ],

                "foreground_pixels": prediction[
                    "foreground_pixels"
                ],

                "raw_mi": prediction["raw_mi"],

                "preprocessing_ms": float(
                    preprocessing_ms
                ),

                "inference_ms": prediction[
                    "inference_ms"
                ],

                "image_quality": quality,

                "runtime_backend": self.runtime_backend
            }
        }


    def _analyze(self, preprocessing_function, *args):

        start = time.perf_counter()

        tensor, quality = preprocessing_function(*args)

        preprocessing_ms = (
            time.perf_counter() - start
        ) * 1000

        prediction = self.infer_tensor(tensor)

        return self._structured_result(
            prediction,
            quality,
            preprocessing_ms
        )


    def analyze_file(self, path):

        return self._analyze(
            preprocess_file,
            path
        )


    def analyze_rgb(self, rgb):

        return self._analyze(
            preprocess_rgb,
            rgb
        )


    def analyze_camera_frame(self, frame, color_order):

        return self._analyze(
            preprocess_camera_frame,
            frame,
            color_order
        )
