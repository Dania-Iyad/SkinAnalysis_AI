"""
Smart Mirror Skin Type Classification.

Primary model: Float32.
Alternative model: Float16.

Expected input: face-focused facial skin image.
Output classes: dry, normal, oily.
"""

import json
import time
import hashlib
import argparse

from pathlib import Path

import numpy as np

from ai_edge_litert.interpreter import Interpreter

from preprocessing import (
    preprocess_rgb,
    preprocess_bgr,
    preprocess_image_file
)


PACKAGE_ROOT = Path(__file__).resolve().parents[1]

CLASSES = ["dry", "normal", "oily"]


class SkinTypeClassifier:

    def __init__(
        self,
        variant="float32",
        num_threads=1
    ):

        if variant not in ("float32", "float16"):

            raise ValueError("Unsupported model variant.")

        if not isinstance(num_threads, int) or num_threads < 1:

            raise ValueError("num_threads must be positive.")

        self.variant = variant

        self.model_path = (
            PACKAGE_ROOT /
            "models" /
            f"skin_type_{variant}.tflite"
        )

        config = json.loads(
            (
                PACKAGE_ROOT /
                "config" /
                "deployment_config.json"
            ).read_text(encoding="utf-8")
        )

        hash_key = (
            "primary_deployment_model_sha256"
            if variant == "float32"
            else "alternative_deployment_model_sha256"
        )

        actual_hash = hashlib.sha256(
            self.model_path.read_bytes()
        ).hexdigest()

        if actual_hash != config[hash_key]:

            raise RuntimeError("Model integrity check failed.")

        self.interpreter = Interpreter(

            model_path=str(self.model_path),

            num_threads=num_threads
        )

        self.interpreter.allocate_tensors()

        self.input_info = (
            self.interpreter.get_input_details()[0]
        )

        self.output_info = (
            self.interpreter.get_output_details()[0]
        )

        if self.input_info["shape"].tolist() != [
            1, 224, 224, 3
        ]:

            raise RuntimeError("Invalid model input shape.")

        if self.output_info["shape"].tolist() != [1, 3]:

            raise RuntimeError("Invalid model output shape.")

        if self.input_info["dtype"] != np.float32:

            raise RuntimeError("Invalid input dtype.")

        if self.output_info["dtype"] != np.float32:

            raise RuntimeError("Invalid output dtype.")


    def predict_tensor(self, tensor):

        tensor = np.asarray(tensor)

        if tensor.shape != (1, 224, 224, 3):

            raise ValueError("Invalid input tensor shape.")

        if tensor.dtype != np.float32:

            raise TypeError("Expected float32 tensor.")

        if not np.isfinite(tensor).all():

            raise ValueError("Invalid tensor values.")

        if tensor.min() < 0 or tensor.max() > 255:

            raise ValueError("Invalid tensor pixel range.")

        tensor = np.ascontiguousarray(tensor)

        start = time.perf_counter()

        self.interpreter.set_tensor(
            self.input_info["index"],
            tensor
        )

        self.interpreter.invoke()

        probabilities = self.interpreter.get_tensor(
            self.output_info["index"]
        )[0]

        inference_ms = (
            time.perf_counter() - start
        ) * 1000

        if not np.isfinite(probabilities).all():

            raise RuntimeError("Invalid model output.")

        if np.any(probabilities < 0) or np.any(probabilities > 1):

            raise RuntimeError("Invalid probability range.")

        if not np.isclose(
            probabilities.sum(),
            1.0,
            atol=1e-5
        ):

            raise RuntimeError("Invalid probability sum.")

        index = int(np.argmax(probabilities))

        return {

            "skin_type": CLASSES[index],

            "class_index": index,

            "confidence": float(probabilities[index]),

            "probabilities": {

                name: float(probabilities[i])

                for i, name in enumerate(CLASSES)
            },

            "model_variant": self.variant,

            "inference_ms": float(inference_ms),

            "clinically_validated": False
        }


    def predict_rgb(self, image):

        return self.predict_tensor(
            preprocess_rgb(image)
        )


    def predict_bgr(self, image):

        return self.predict_tensor(
            preprocess_bgr(image)
        )


    def predict_file(self, image_path):

        return self.predict_tensor(
            preprocess_image_file(image_path)
        )


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--image",
        required=True
    )

    parser.add_argument(
        "--variant",
        choices=["float32", "float16"],
        default="float32"
    )

    parser.add_argument(
        "--threads",
        type=int,
        default=1
    )

    args = parser.parse_args()

    classifier = SkinTypeClassifier(

        variant=args.variant,

        num_threads=args.threads
    )

    result = classifier.predict_file(args.image)

    print(json.dumps(result, indent=4))


if __name__ == "__main__":

    main()
