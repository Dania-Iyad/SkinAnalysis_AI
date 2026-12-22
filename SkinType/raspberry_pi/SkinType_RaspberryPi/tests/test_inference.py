import sys
import json
import hashlib

from pathlib import Path

import cv2
import numpy as np

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(
    0,
    str(ROOT / "src")
)

from preprocessing import (
    preprocess_rgb,
    preprocess_bgr,
    preprocess_image_file
)

from skin_type_inference import (
    SkinTypeClassifier,
    CLASSES
)

expected = json.loads(
    (
        ROOT /
        "tests" /
        "expected_predictions.json"
    ).read_text(encoding="utf-8")
)

image_path = ROOT / expected["image"]

assert hashlib.sha256(
    image_path.read_bytes()
).hexdigest() == expected["image_sha256"]

with Image.open(image_path) as image:

    rgb = np.asarray(
        image.convert("RGB"),
        dtype=np.uint8
    )

bgr = cv2.cvtColor(
    rgb,
    cv2.COLOR_RGB2BGR
)

rgb_tensor = preprocess_rgb(rgb)

bgr_tensor = preprocess_bgr(bgr)

file_tensor = preprocess_image_file(image_path)

assert rgb_tensor.shape == (1, 224, 224, 3)

assert rgb_tensor.dtype == np.float32

assert np.array_equal(
    rgb_tensor,
    bgr_tensor
)

assert np.array_equal(
    rgb_tensor,
    file_tensor
)

print("RGB/BGR/file preprocessing consistency: PASS")

for variant in ["float32", "float16"]:

    classifier = SkinTypeClassifier(

        variant=variant,

        num_threads=1
    )

    result = classifier.predict_file(image_path)

    reference = expected["predictions"][variant]

    actual_probabilities = np.array([

        result["probabilities"][name]

        for name in CLASSES
    ])

    reference_probabilities = np.array([

        reference["probabilities"][name]

        for name in CLASSES
    ])

    max_difference = float(
        np.abs(
            actual_probabilities -
            reference_probabilities
        ).max()
    )

    tolerance = expected[
        "probability_tolerances"
    ][variant]

    assert max_difference <= tolerance, (
        f"{variant} numerical mismatch: {max_difference}"
    )

    assert result["class_index"] == (
        reference["class_index"]
    ), f"{variant} prediction mismatch"

    print(f"\nModel: {variant}")
    print("Prediction:", result["skin_type"])
    print("Maximum probability difference:", max_difference)
    print("Inference time (ms):", result["inference_ms"])
    print("Inference test: PASS")

print("\nALL INFERENCE TESTS PASSED")

print(
    "Synthetic image test verifies technical consistency, "
    "not skin classification accuracy."
)
