
"""
Smart Mirror — Skin Type Preprocessing

Input:
    Face-focused RGB or BGR uint8 image.

Output:
    Float32 tensor with shape (1, 224, 224, 3).
    Pixel range: 0–255.

No external normalization.
No CLAHE.
No padding.
No ROI segmentation.
No MediaPipe.
"""

from pathlib import Path

import cv2
import numpy as np

from PIL import Image, ImageOps


IMAGE_SIZE = (224, 224)


def preprocess_rgb(image):

    image = np.asarray(image)

    if image.ndim != 3 or image.shape[2] != 3:

        raise ValueError(
            "Expected RGB image with shape H x W x 3."
        )

    if image.size == 0:

        raise ValueError("Empty image.")

    if image.dtype != np.uint8:

        raise TypeError(
            "Expected uint8 RGB image."
        )

    # Cast BEFORE resizing to preserve fractional pixels.
    image = image.astype(np.float32)

    resized = cv2.resize(
        image,
        IMAGE_SIZE,
        interpolation=cv2.INTER_LINEAR
    )

    tensor = np.ascontiguousarray(
        resized[np.newaxis, ...],
        dtype=np.float32
    )

    if tensor.shape != (1, 224, 224, 3):

        raise ValueError(
            f"Unexpected input shape: {tensor.shape}"
        )

    if not np.isfinite(tensor).all():

        raise ValueError("Non-finite input values.")

    if tensor.min() < 0 or tensor.max() > 255:

        raise ValueError("Unexpected pixel range.")

    return tensor


def preprocess_bgr(image):

    image = np.asarray(image)

    if image.ndim != 3 or image.shape[2] != 3:

        raise ValueError(
            "Expected BGR image with shape H x W x 3."
        )

    if image.size == 0:

        raise ValueError("Empty image.")

    if image.dtype != np.uint8:

        raise TypeError(
            "Expected uint8 BGR image."
        )

    rgb = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2RGB
    )

    return preprocess_rgb(rgb)


def preprocess_image_file(image_path):

    image_path = Path(image_path)

    if not image_path.is_file():

        raise FileNotFoundError(image_path)

    # Correct EXIF orientation for external photos.
    with Image.open(image_path) as image:

        image = ImageOps.exif_transpose(image)
        image = image.convert("RGB")

        rgb = np.asarray(
            image,
            dtype=np.uint8
        )

    return preprocess_rgb(rgb)
