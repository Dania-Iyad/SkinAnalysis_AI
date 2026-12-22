
from pathlib import Path
import importlib.util
import numpy as np
import cv2
from PIL import Image, ImageOps


INPUT_HEIGHT = 320
INPUT_WIDTH = 320
INPUT_CHANNELS = 3

INPUT_SHAPE = (1, 320, 320, 3)
INPUT_DTYPE = np.float32

PIXEL_MIN = 0.0
PIXEL_MAX = 255.0


class InvalidInputError(ValueError):
    """Invalid or unsupported image input."""


_FROZEN_PATH = (
    Path(__file__).resolve().parent
    / "frozen_preprocessing.py"
)

_spec = importlib.util.spec_from_file_location(
    "_wrinkles_frozen_preprocessing",
    _FROZEN_PATH
)

_frozen = importlib.util.module_from_spec(_spec)

_spec.loader.exec_module(_frozen)


def validate_rgb_array(rgb):

    if not isinstance(rgb, np.ndarray):
        raise InvalidInputError(
            "Expected a NumPy array."
        )

    if rgb.ndim != 3:
        raise InvalidInputError(
            "Expected HWC image."
        )

    if rgb.shape[2] != 3:
        raise InvalidInputError(
            "Expected exactly three RGB channels."
        )

    if rgb.shape[0] == 0 or rgb.shape[1] == 0:
        raise InvalidInputError(
            "Empty image."
        )

    if rgb.dtype != np.uint8:
        raise InvalidInputError(
            "Expected uint8 image."
        )

    return np.ascontiguousarray(rgb)


def validate_model_batch(batch):

    if not isinstance(batch, np.ndarray):
        raise InvalidInputError(
            "Expected NumPy model input."
        )

    if batch.shape != INPUT_SHAPE:
        raise InvalidInputError(
            f"Invalid model input shape: {batch.shape}"
        )

    if batch.dtype != INPUT_DTYPE:
        raise InvalidInputError(
            "Model input must be float32."
        )

    if not np.isfinite(batch).all():
        raise InvalidInputError(
            "Non-finite model input."
        )

    if float(batch.min()) < PIXEL_MIN:
        raise InvalidInputError(
            "Pixel values below zero."
        )

    if float(batch.max()) > PIXEL_MAX:
        raise InvalidInputError(
            "Pixel values above 255."
        )

    return np.ascontiguousarray(batch)


def _format_batch(processed):

    batch = np.asarray(processed)

    if batch.shape == (320, 320, 3):
        batch = batch[None, ...]

    return validate_model_batch(batch)


def prepare_rgb_array(rgb):

    rgb = validate_rgb_array(rgb)

    processed = _frozen.preprocess_rgb_array(rgb)

    return _format_batch(processed)


def prepare_bgr_frame(frame):

    frame = validate_rgb_array(frame)

    rgb = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2RGB
    )

    return prepare_rgb_array(rgb)


def prepare_image_file(path):

    if not isinstance(path, (str, Path)):
        raise InvalidInputError(
            "Expected a valid file path."
        )

    path = Path(path)

    if not path.is_file():
        raise InvalidInputError(
            "Image file does not exist."
        )

    try:

        processed = _frozen.preprocess_rgb_file(path)

        return _format_batch(processed)

    except InvalidInputError:
        raise

    except (OSError, ValueError, TypeError, SyntaxError) as exc:

        raise InvalidInputError(
            f"Image decoding or preprocessing failed: {exc}"
        ) from exc


def assess_image_quality(rgb):

    # Diagnostic only.
    # No arbitrary acceptance thresholds.
    # No image enhancement or pixel modification.

    rgb = validate_rgb_array(rgb)

    gray = cv2.cvtColor(
        rgb,
        cv2.COLOR_RGB2GRAY
    )

    return {

        "width": int(rgb.shape[1]),

        "height": int(rgb.shape[0]),

        "mean_brightness":
            float(gray.mean()),

        "brightness_std":
            float(gray.std()),

        "laplacian_variance":
            float(
                cv2.Laplacian(
                    gray,
                    cv2.CV_64F
                ).var()
            ),

        "zero_intensity_fraction":
            float(np.mean(gray == 0)),

        "maximum_intensity_fraction":
            float(np.mean(gray == 255)),

        "quality_status":
            "DIAGNOSTIC_ONLY",

        "quality_thresholds_validated": False,

        "whole_face_verified": False
    }
