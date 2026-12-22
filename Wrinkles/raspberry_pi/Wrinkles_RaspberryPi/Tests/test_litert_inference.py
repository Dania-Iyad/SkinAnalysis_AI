from pathlib import Path
import argparse
import importlib.util
import json
import sys
import time
import statistics
import resource
import tempfile
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]

parser = argparse.ArgumentParser()

parser.add_argument("--image", type=Path)
parser.add_argument("--threads", type=int, default=1)
parser.add_argument("--runs", type=int, default=10)
parser.add_argument("--experimental", action="store_true")
parser.add_argument("--report", type=Path)

args = parser.parse_args()

if args.threads not in (1, 2, 4):
    parser.error("Threads must be 1, 2 or 4")

if args.runs < 1:
    parser.error("Runs must be positive")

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
    num_threads=args.threads,
    experimental_mode=args.experimental,
    allow_kaggle_test_fallback=False
)

timings = []
end_to_end = []
results = []

try:

    with tempfile.TemporaryDirectory() as tmp:

        image = args.image

        if image is None:

            image = Path(tmp) / "synthetic.png"

            Image.new(
                "RGB",
                (320, 320),
                (128, 128, 128)
            ).save(image)

        if not image.is_file():
            raise FileNotFoundError(image)

        for _ in range(3):

            warmup = engine.analyze_image_file(image)

            assert warmup["result_status"] == "NOT_VALIDATED"

        for _ in range(args.runs):

            start = time.perf_counter()

            result = engine.analyze_image_file(image)

            end_to_end.append(
                (time.perf_counter() - start) * 1000
            )

            assert result["result_status"] == "NOT_VALIDATED"

            assert result["wrinkles_detected"] is None
            assert result["wrinkles_measure"] is None

            assert result["clinically_validated"] is False

            assert result["longitudinally_validated"] is False

            assert result["inference_ms"] is not None

            assert result["inference_ms"] >= 0

            assert (
                "experimental_diagnostics" in result
            ) == args.experimental

            timings.append(result["inference_ms"])

            results.append(result)

        diagnostics = [

            r.get("experimental_diagnostics")

            for r in results
        ]

        repeatable = all(
            d == diagnostics[0]
            for d in diagnostics
        )

        report = {

            "test_status": "PASS",

            "runtime_fallback_allowed": False,

            "threads": args.threads,

            "input_type": (
                "USER_SUPPLIED_IMAGE"
                if args.image
                else "SYNTHETIC_SMOKE_TEST"
            ),

            "runs": args.runs,

            "median_inference_ms": statistics.median(
                timings
            ),

            "median_end_to_end_ms": statistics.median(
                end_to_end
            ),

            "minimum_inference_ms": min(timings),

            "maximum_inference_ms": max(timings),

            "process_peak_rss_mib": (
                resource.getrusage(
                    resource.RUSAGE_SELF
                ).ru_maxrss / 1024
            ),

            "rss_scope": "ENTIRE_PROCESS_NOT_MODEL_ONLY",

            "experimental_repeatability": (
                repeatable
                if args.experimental
                else None
            ),

            "result": results[-1],

            "formal_parity_verified": False,

            "production_approved": False,

            "deployment_approved": False
        }

        print(json.dumps(report, indent=2))

        if args.report:

            args.report.write_text(
                json.dumps(report, indent=2)
            )

finally:

    engine.close()
