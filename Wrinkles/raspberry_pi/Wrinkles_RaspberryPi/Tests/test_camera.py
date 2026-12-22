from pathlib import Path
import argparse
import importlib.util
import json
import sys
import time
from picamera2 import Picamera2

ROOT = Path(__file__).resolve().parents[1]

parser = argparse.ArgumentParser()

parser.add_argument(
    "--experimental",
    action="store_true"
)

parser.add_argument(
    "--report",
    type=Path
)

args = parser.parse_args()

sys.dont_write_bytecode = True

sys.path.insert(0, str(ROOT / "Source"))

spec = importlib.util.spec_from_file_location(
    "wrinkles_inference",
    ROOT / "Source/inference.py"
)

module = importlib.util.module_from_spec(spec)

sys.modules[spec.name] = module

spec.loader.exec_module(module)

engine = module.WrinklesInference(
    num_threads=1,
    experimental_mode=args.experimental,
    allow_kaggle_test_fallback=False
)

camera = None

try:

    camera = Picamera2()

    configuration = camera.create_still_configuration(
        main={
            "size": (1280, 720),
            "format": "RGB888"
        }
    )

    camera.configure(configuration)

    camera.start()

    time.sleep(2)

    frame = camera.capture_array("main")

    assert frame.ndim == 3
    assert frame.shape[2] == 3
    assert str(frame.dtype) == "uint8"

    # Picamera2 RGB888 arrays use BGR byte order.
    # Confirm actual color order on the target camera.

    result = engine.analyze_bgr_frame(frame)

    assert result["result_status"] == "NOT_VALIDATED"

    assert result["wrinkles_detected"] is None
    assert result["wrinkles_measure"] is None

    report = {

        "camera_capture_passed": True,

        "camera_inference_passed": True,

        "frame_shape": list(frame.shape),

        "frame_dtype": str(frame.dtype),

        "camera_format": "RGB888",

        "expected_array_order": "BGR",

        "physical_color_order_verified": False,

        "whole_face_verified": False,

        "image_saved": False,

        "result": result,

        "production_approved": False
    }

    print(json.dumps(report, indent=2))

    if args.report:

        args.report.write_text(
            json.dumps(report, indent=2)
        )

finally:

    try:

        if camera is not None:
            camera.close()

    finally:

        engine.close()
