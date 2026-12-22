import sys
import tempfile

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(
    0,
    str(ROOT / "src")
)

from picamera2 import Picamera2

from PIL import Image

from camera_capture import capture_image


cameras = Picamera2.global_camera_info()

assert cameras, "No Raspberry Pi camera detected."

print("Detected cameras:", cameras)

with tempfile.TemporaryDirectory() as directory:

    output = Path(directory) / "camera_test.jpg"

    capture_image(output)

    with Image.open(output) as image:

        image.verify()

    with Image.open(output) as image:

        print("Captured image size:", image.size)

        assert image.width > 0
        assert image.height > 0

print("Camera capture test: PASS")

print(
    "This verifies camera capture only, "
    "not face framing or skin classification accuracy."
)
