"""Smart Mirror Acne — frozen deployment preprocessing.

Dependencies: numpy, OpenCV, Pillow.
No TensorFlow, PyTorch or helper models required.
"""

from pathlib import Path

import cv2
import numpy as np

from PIL import Image, ImageOps


INPUT_WIDTH = 416
INPUT_HEIGHT = 416
INPUT_SHAPE = (1, 416, 416, 3)


class PreprocessingError(ValueError):
    """Raised when an input image cannot be processed safely."""


def validate_image_array(image):
    """Validate an unnormalized uint8 RGB/BGR image."""

    if not isinstance(image, np.ndarray):
        raise PreprocessingError(
            "Input must be a NumPy array."
        )

    if image.ndim != 3 or image.shape[2] != 3:
        raise PreprocessingError(
            "Expected image shape (height, width, 3)."
        )

    if image.shape[0] <= 0 or image.shape[1] <= 0:
        raise PreprocessingError(
            "Image dimensions must be positive."
        )

    if image.dtype != np.uint8:
        raise PreprocessingError(
            "Expected uint8 pixels in range 0-255."
        )

    return image


def load_image_rgb(image_path):
    """Decode an image, correct EXIF orientation and return RGB."""

    path = Path(image_path)

    if not path.is_file():
        raise PreprocessingError(
            f"Image file not found: {path}"
        )

    try:
        with Image.open(path) as image:

            corrected = ImageOps.exif_transpose(image)

            rgb = np.array(
                corrected.convert("RGB"),
                dtype=np.uint8
            )

    except Exception as exc:

        raise PreprocessingError(
            f"Image decoding failed: {path.name}"
        ) from exc

    return validate_image_array(rgb)


def preprocess_rgb(image):
    """Convert whole-face RGB uint8 input to model-ready Float32."""

    image = validate_image_array(image)

    original_height, original_width = image.shape[:2]

    resized = cv2.resize(
        image,
        (INPUT_WIDTH, INPUT_HEIGHT),
        interpolation=cv2.INTER_LINEAR
    )

    tensor = np.ascontiguousarray(
        resized.astype(np.float32)[None, ...]
    )

    if tensor.shape != INPUT_SHAPE:
        raise PreprocessingError(
            "Unexpected model input shape."
        )

    if not np.isfinite(tensor).all():
        raise PreprocessingError(
            "Non-finite model input."
        )

    if tensor.min() < 0 or tensor.max() > 255:
        raise PreprocessingError(
            "Model input outside the expected pixel range."
        )

    metadata = {
        "original_width": int(original_width),
        "original_height": int(original_height),
        "input_width": INPUT_WIDTH,
        "input_height": INPUT_HEIGHT,
        "coordinate_reference": "ORIGINAL_RGB_IMAGE"
    }

    return tensor, metadata


def preprocess_bgr(image):
    """Preprocess an OpenCV camera frame in BGR order."""

    image = validate_image_array(image)

    rgb = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2RGB
    )

    return preprocess_rgb(rgb)


def preprocess_file(image_path):
    """Preprocess an image file using the training-compatible decoder."""

    rgb = load_image_rgb(image_path)

    tensor, metadata = preprocess_rgb(rgb)

    metadata["coordinate_reference"] = (
        "EXIF_CORRECTED_ORIGINAL_IMAGE"
    )

    return tensor, metadata
