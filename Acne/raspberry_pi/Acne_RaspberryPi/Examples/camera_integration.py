"""Integrate Acne inference with the existing camera pipeline."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from src.inference import AcneInference


class AcneCameraIntegration:

    def __init__(self, num_threads=1):

        self.model = AcneInference(
            num_threads=num_threads,
            backend="litert"
        )

    def analyze_bgr_frame(self, frame):

        # Use a whole-face uint8 BGR frame
        # from the existing camera pipeline.
        #
        # Do not crop, normalize, segment or
        # save the face image.

        return self.model.analyze_bgr(frame)

    def analyze_rgb_frame(self, frame):

        return self.model.analyze_rgb(frame)


# Example integration:
#
# acne = AcneCameraIntegration(num_threads=1)
#
# frame = existing_camera.capture_array()
#
# result = acne.analyze_rgb_frame(frame)
#
# Confirm the actual camera color order first.
#
# On failure, handle the exception at system level.
# Never substitute a negative Acne result.
