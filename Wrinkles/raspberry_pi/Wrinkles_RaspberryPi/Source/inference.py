
from pathlib import Path
from importlib.metadata import version
import importlib.util
import hashlib
import json
import threading
import time
import numpy as np


ROOT = Path(__file__).resolve().parent.parent

CONFIG_PATH = (
    ROOT / "Config/Wrinkles_Inference_LOCKED.json"
)

EXPECTED_CONFIG_SHA = "aca41c21aea31b944022d81d535e29328351565a7f42227577d714f4b59e9513"

MODEL_VERSION = "WRINKLES_V3_DETECTION_EXPERIMENTAL"
MODEL_VARIANT = "TFLITE_FLOAT32"

INPUT_SHAPE = (1, 320, 320, 3)
OUTPUT_SHAPE = (1, 320, 320, 1)


class ModelInitializationError(RuntimeError):
    pass


class InvalidModelOutputError(RuntimeError):
    pass


def sha256_file(path):

    h = hashlib.sha256()

    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)

    return h.hexdigest()


def load_preprocessing():

    path = (
        Path(__file__).resolve().parent
        / "preprocessing.py"
    )

    spec = importlib.util.spec_from_file_location(
        "_wrinkles_deployment_preprocessing",
        path
    )

    module = importlib.util.module_from_spec(spec)

    spec.loader.exec_module(module)

    return module


def validate_model_output(output):

    if not isinstance(output, np.ndarray):
        raise InvalidModelOutputError(
            "Expected NumPy output."
        )

    if output.shape != OUTPUT_SHAPE:
        raise InvalidModelOutputError(
            "Invalid output shape."
        )

    if output.dtype != np.float32:
        raise InvalidModelOutputError(
            "Invalid output dtype."
        )

    if not np.isfinite(output).all():
        raise InvalidModelOutputError(
            "Non-finite model output."
        )

    if float(output.min()) < 0:
        raise InvalidModelOutputError(
            "Probability below zero."
        )

    if float(output.max()) > 1:
        raise InvalidModelOutputError(
            "Probability above one."
        )

    return output


class WrinklesInference:

    def __init__(
        self,
        num_threads=1,
        *,
        experimental_mode=False,
        allow_kaggle_test_fallback=False
    ):

        if type(num_threads) is not int:
            raise ValueError(
                "num_threads must be an integer."
            )

        if num_threads not in (1, 2, 4):
            raise ValueError(
                "Allowed threads: 1, 2, 4."
            )

        if type(experimental_mode) is not bool:
            raise ValueError(
                "experimental_mode must be boolean."
            )

        if type(allow_kaggle_test_fallback) is not bool:
            raise ValueError(
                "Fallback flag must be boolean."
            )

        self.num_threads = num_threads

        self.experimental_mode = experimental_mode

        self._lock = threading.Lock()

        self._interpreter = None

        try:

            if sha256_file(CONFIG_PATH) != EXPECTED_CONFIG_SHA:

                raise ModelInitializationError(
                    "Inference configuration integrity failure."
                )

            self.config = json.loads(
                CONFIG_PATH.read_text(encoding="utf-8")
            )

            self.model_path = (
                ROOT / self.config["model_relative_path"]
            )

            if sha256_file(self.model_path) != self.config["model_sha256"]:

                raise ModelInitializationError(
                    "Model SHA256 mismatch."
                )

            preprocessing_path = (
                Path(__file__).resolve().parent
                / "preprocessing.py"
            )

            frozen_path = (
                Path(__file__).resolve().parent
                / "frozen_preprocessing.py"
            )

            if sha256_file(preprocessing_path) != self.config["preprocessing_sha256"]:

                raise ModelInitializationError(
                    "Preprocessing integrity failure."
                )

            if sha256_file(frozen_path) != self.config["frozen_preprocessing_sha256"]:

                raise ModelInitializationError(
                    "Frozen preprocessing integrity failure."
                )

            self.preprocessing = load_preprocessing()

            self.threshold = np.float32(
                self.config["segmentation_threshold"][
                    "exact_float32_value"
                ]
            )

            self.minimum_pixels = int(
                self.config["detection_rule"][
                    "minimum_foreground_pixels"
                ]
            )

            self.runtime_fallback_reason = None

            try:

                installed_version = version(
                    "ai-edge-litert"
                )

                if installed_version != "2.4.0":

                    raise RuntimeError(
                        "LiteRT 2.4.0 is required."
                    )

                from ai_edge_litert.interpreter import Interpreter

                self.runtime = "AI_EDGE_LITERT"

                self.runtime_version = installed_version

            except Exception as exc:

                # No automatic TensorFlow fallback on the Pi.
                # Explicitly permitted for Kaggle testing only.

                if not allow_kaggle_test_fallback:

                    raise ModelInitializationError(
                        "Required LiteRT runtime unavailable."
                    ) from exc

                self.runtime_fallback_reason = (
                    type(exc).__name__ + ": " + str(exc)
                )

                import tensorflow as tf

                Interpreter = tf.lite.Interpreter

                self.runtime = "TENSORFLOW_LITE_TEST_FALLBACK"

                self.runtime_version = tf.__version__

            start = time.perf_counter_ns()

            self._interpreter = Interpreter(
                model_path=str(self.model_path),
                num_threads=num_threads
            )

            self._interpreter.allocate_tensors()

            self.initialization_ms = (
                time.perf_counter_ns() - start
            ) / 1e6

            inputs = self._interpreter.get_input_details()
            outputs = self._interpreter.get_output_details()

            if len(inputs) != 1 or len(outputs) != 1:

                raise ModelInitializationError(
                    "Expected one input and one output."
                )

            self._input = inputs[0]
            self._output = outputs[0]

            if tuple(self._input["shape"]) != INPUT_SHAPE:

                raise ModelInitializationError(
                    "Unexpected input shape."
                )

            if tuple(self._output["shape"]) != OUTPUT_SHAPE:

                raise ModelInitializationError(
                    "Unexpected output shape."
                )

            if self._input["dtype"] != np.float32:

                raise ModelInitializationError(
                    "Unexpected input dtype."
                )

            if self._output["dtype"] != np.float32:

                raise ModelInitializationError(
                    "Unexpected output dtype."
                )

        except ModelInitializationError:
            raise

        except Exception as exc:

            raise ModelInitializationError(
                "Model initialization failed."
            ) from exc


    def _base_result(self, status):

        return {

            "wrinkles_detected": None,

            "wrinkles_measure": None,

            "measurement_id": "WIAR_V1",

            "measurement_unit": "percent_of_entire_image",

            "result_status": status,

            "model_version": MODEL_VERSION,

            "model_variant": MODEL_VARIANT,

            "inference_ms": None,

            "clinically_validated": False,

            "longitudinally_validated": False
        }


    def _predict_batch(self, batch):

        batch = self.preprocessing.validate_model_batch(
            batch
        )

        with self._lock:

            if self._interpreter is None:

                raise RuntimeError(
                    "Interpreter is closed."
                )

            start = time.perf_counter_ns()

            self._interpreter.set_tensor(
                self._input["index"],
                batch
            )

            self._interpreter.invoke()

            output = self._interpreter.get_tensor(
                self._output["index"]
            )

            inference_ms = (
                time.perf_counter_ns() - start
            ) / 1e6

        output = validate_model_output(output)

        return output, inference_ms


    def _postprocess(self, output):

        output = validate_model_output(output)

        mask = output >= self.threshold

        foreground_pixels = int(mask.sum())

        detected = bool(
            foreground_pixels >= self.minimum_pixels
        )

        technical_wiar = float(
            100.0 * foreground_pixels / 102400
        )

        return {

            "experimental_wrinkles_detected":
                detected,

            "experimental_foreground_pixels":
                foreground_pixels,

            "experimental_wiar_pct":
                technical_wiar,

            "result_status":
                "EXPERIMENTAL_NOT_VALIDATED",

            "binary_detection_validated": False,

            "measurement_validated": False,

            "measurement_unit":
                "percent_of_entire_image",

            "may_trigger_medical_recommendations":
                False,

            "may_trigger_improvement_tracking":
                False
        }


    def _analyze(self, prepare_function, value):

        try:

            batch = prepare_function(value)

        except self.preprocessing.InvalidInputError:

            return self._base_result(
                "INVALID_INPUT"
            )

        except Exception:

            return self._base_result(
                "INFERENCE_FAILED"
            )

        try:

            output, inference_ms = self._predict_batch(
                batch
            )

            diagnostics = self._postprocess(output)

        except InvalidModelOutputError:

            return self._base_result(
                "INVALID_MODEL_OUTPUT"
            )

        except Exception:

            return self._base_result(
                "INFERENCE_FAILED"
            )

        result = self._base_result(
            "NOT_VALIDATED"
        )

        result["inference_ms"] = float(
            inference_ms
        )

        # Private academic diagnostics are opt-in.
        # Never populate the public validated fields.

        if self.experimental_mode:

            result["experimental_diagnostics"] = diagnostics

        return result


    def analyze_image_file(self, path):

        return self._analyze(
            self.preprocessing.prepare_image_file,
            path
        )


    def analyze_rgb_array(self, rgb):

        return self._analyze(
            self.preprocessing.prepare_rgb_array,
            rgb
        )


    def analyze_bgr_frame(self, frame):

        return self._analyze(
            self.preprocessing.prepare_bgr_frame,
            frame
        )


    def runtime_information(self):

        return {

            "runtime": self.runtime,

            "runtime_version": self.runtime_version,

            "runtime_fallback_reason":
                self.runtime_fallback_reason,

            "num_threads": self.num_threads,

            "initialization_ms":
                float(self.initialization_ms),

            "model_variant": MODEL_VARIANT,

            "experimental_mode":
                self.experimental_mode,

            "deployment_approved": False
        }


    def close(self):

        with self._lock:

            self._interpreter = None
