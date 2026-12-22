from pathlib import Path

from PIL import Image, ImageOps

import numpy as np
import cv2


INPUT_SIZE = 320
MASK_THRESHOLD = 0.50


def preprocess_rgb_array(rgb):
    """
    Accept a correctly oriented Whole-Face RGB uint8 image.

    Returns:
        Contiguous float32 array, (320, 320, 3),
        pixel range 0–255.

    No normalization, padding, cropping or enhancement.
    """

    if not isinstance(rgb, np.ndarray):
        raise TypeError("RGB input must be a NumPy array.")

    if rgb.ndim != 3 or rgb.shape[2] != 3:
        raise ValueError("Expected H x W x 3 RGB input.")

    if rgb.shape[0] == 0 or rgb.shape[1] == 0:
        raise ValueError("Empty image.")

    if rgb.dtype != np.uint8:
        raise ValueError("Expected uint8 RGB source.")

    output = cv2.resize(
        rgb.astype(np.float32),
        (INPUT_SIZE, INPUT_SIZE),
        interpolation=cv2.INTER_LINEAR
    )

    output = np.ascontiguousarray(output)

    if output.shape != (INPUT_SIZE, INPUT_SIZE, 3):
        raise ValueError("Invalid output shape.")

    if output.dtype != np.float32:
        raise ValueError("Invalid output dtype.")

    if not np.isfinite(output).all():
        raise ValueError("Non-finite RGB values.")

    if output.min() < 0 or output.max() > 255:
        raise ValueError("RGB output outside 0–255.")

    return output


def preprocess_rgb_file(path):
    """
    Decode an image, correct EXIF orientation,
    convert to RGB and apply the shared RGB pipeline.
    """

    with Image.open(Path(path)) as image:

        image = ImageOps.exif_transpose(image)

        rgb = np.asarray(
            image.convert("RGB"),
            dtype=np.uint8
        )

    return preprocess_rgb_array(rgb)


def load_original_mask(path):
    """
    Load an original 1024x1024 binary manual annotation.
    Non-identity orientation requires explicit review.
    """

    with Image.open(Path(path)) as image:

        if image.mode != "L":
            raise ValueError("Expected grayscale mask.")

        if int(image.getexif().get(274, 1)) != 1:
            raise ValueError("Mask orientation requires review.")

        mask = np.asarray(
            image,
            dtype=np.uint8
        )

    if mask.shape != (1024, 1024):
        raise ValueError("Invalid original mask dimensions.")

    if not np.isin(mask, [0, 255]).all():
        raise ValueError("Invalid original mask values.")

    return (mask == 255).astype(np.uint8)


def preprocess_binary_mask(mask):
    """
    Convert an original binary annotation into the
    approved training target.

    INTER_AREA + coverage threshold >= 0.50.
    This is NOT a model prediction threshold.
    """

    if not isinstance(mask, np.ndarray):
        raise TypeError("Mask must be a NumPy array.")

    if mask.shape != (1024, 1024):
        raise ValueError("Invalid original mask shape.")

    if mask.dtype != np.uint8:
        raise ValueError("Expected uint8 binary source mask.")

    if not np.isin(mask, [0, 1]).all():
        raise ValueError("Expected binary values 0 and 1.")

    area = cv2.resize(
        mask.astype(np.float32),
        (INPUT_SIZE, INPUT_SIZE),
        interpolation=cv2.INTER_AREA
    )

    if not np.isfinite(area).all():
        raise ValueError("Non-finite resized mask.")

    if area.min() < -1e-6 or area.max() > 1 + 1e-6:
        raise ValueError("Invalid fractional mask range.")

    target = (
        area >= MASK_THRESHOLD
    ).astype(np.float32)

    target = np.ascontiguousarray(
        target[..., None]
    )

    return target


def preprocess_mask_file(path):

    return preprocess_binary_mask(
        load_original_mask(path)
    )


def make_inference_batch(rgb):
    """
    Prepare one correctly oriented RGB uint8 image
    for a single-image inference batch.
    """

    return np.ascontiguousarray(
        preprocess_rgb_array(rgb)[None, ...]
    )
