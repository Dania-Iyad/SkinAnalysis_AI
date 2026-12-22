
"""
Smart Mirror AI — Pigmentation Deployment Preprocessing

Input:
    Whole-face image file or RGB/BGR uint8 camera array.

Output:
    Float32 tensor (1, 224, 224, 3), range [0, 255].

Dependencies:
    NumPy, OpenCV, Pillow.

TensorFlow is NOT required.
"""

from pathlib import Path

import cv2
import numpy as np

from PIL import Image, ImageOps


INPUT_HEIGHT = 224
INPUT_WIDTH = 224
INPUT_SHAPE = (1, 224, 224, 3)


def validate_rgb_array(rgb):

    if not isinstance(rgb, np.ndarray):
        raise TypeError("Expected NumPy array")

    if rgb.ndim != 3:
        raise ValueError("Expected H x W x 3 image")

    if rgb.shape[2] != 3:
        raise ValueError("Expected three RGB channels")

    if rgb.shape[0] < 2 or rgb.shape[1] < 2:
        raise ValueError("Invalid image dimensions")

    if rgb.dtype != np.uint8:
        raise ValueError("Expected uint8 source image")

    return np.ascontiguousarray(rgb)


def load_rgb_image(path):

    path = Path(path)

    if not path.is_file():
        raise FileNotFoundError(str(path))

    with Image.open(path) as original:

        corrected = ImageOps.exif_transpose(
            original
        )

        if corrected.mode in ("RGBA", "LA"):
            raise ValueError(
                "Alpha-channel image is unsupported"
            )

        if "transparency" in corrected.info:
            raise ValueError(
                "Transparent image is unsupported"
            )

        rgb = np.array(
            corrected.convert("RGB"),
            dtype=np.uint8,
            copy=True
        )

    return validate_rgb_array(rgb)


def assess_image_quality(rgb):

    rgb = validate_rgb_array(rgb)

    gray = cv2.cvtColor(
        rgb,
        cv2.COLOR_RGB2GRAY
    )

    return {
        "height": int(rgb.shape[0]),
        "width": int(rgb.shape[1]),

        "mean_brightness": float(
            gray.mean()
        ),

        "brightness_std": float(
            gray.std()
        ),

        "dark_pixel_fraction": float(
            np.mean(gray <= 5)
        ),

        "bright_pixel_fraction": float(
            np.mean(gray >= 250)
        ),

        "laplacian_variance": float(
            cv2.Laplacian(
                gray,
                cv2.CV_64F
            ).var()
        ),

        "constant_image": bool(
            np.all(rgb == rgb[0, 0])
        ),

        "quality_thresholds_validated": False,

        "capture_quality_validated": False,

        "whole_face_verified": False
    }


def resize_rgb(rgb):

    rgb = validate_rgb_array(rgb)

    # Convert BEFORE resizing to preserve fractional
    # interpolation values, as in TensorFlow training.

    image = rgb.astype(
        np.float32
    )

    resized = cv2.resize(
        image,
        (INPUT_WIDTH, INPUT_HEIGHT),
        interpolation=cv2.INTER_LINEAR
    )

    tensor = np.ascontiguousarray(
        resized[None, ...],
        dtype=np.float32
    )

    if tensor.shape != INPUT_SHAPE:
        raise ValueError("Invalid model input shape")

    if tensor.dtype != np.float32:
        raise ValueError("Invalid model input dtype")

    if not np.isfinite(tensor).all():
        raise ValueError("Non-finite model input")

    if tensor.min() < 0 or tensor.max() > 255:
        raise ValueError("Invalid pixel range")

    return tensor


def preprocess_rgb(rgb):

    rgb = validate_rgb_array(rgb)

    quality = assess_image_quality(rgb)

    if quality["constant_image"]:
        raise ValueError(
            "Constant image cannot support analysis"
        )

    tensor = resize_rgb(rgb)

    return tensor, quality


def preprocess_file(path):

    rgb = load_rgb_image(path)

    return preprocess_rgb(rgb)


def preprocess_camera_frame(frame, color_order):

    if color_order not in ("RGB", "BGR"):
        raise ValueError(
            "Explicit RGB or BGR color order required"
        )

    frame = validate_rgb_array(frame)

    if color_order == "BGR":

        rgb = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

    else:

        rgb = frame

    return preprocess_rgb(rgb)
