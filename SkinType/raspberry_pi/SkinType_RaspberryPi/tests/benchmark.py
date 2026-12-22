import sys
import json
import time
import platform
import argparse

from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(
    0,
    str(ROOT / "src")
)

from preprocessing import preprocess_image_file

from skin_type_inference import SkinTypeClassifier


parser = argparse.ArgumentParser()

parser.add_argument(
    "--iterations",
    type=int,
    default=100
)

parser.add_argument(
    "--threads",
    type=int,
    default=1
)

args = parser.parse_args()

assert args.iterations > 0
assert args.threads > 0

image_path = (
    ROOT /
    "tests" /
    "sample_images" /
    "synthetic_rgb.png"
)

tensor = preprocess_image_file(image_path)

results = {

    "platform": platform.machine(),

    "python": sys.version,

    "iterations": args.iterations,

    "threads": args.threads,

    "models": {}
}

for variant in ["float32", "float16"]:

    classifier = SkinTypeClassifier(

        variant=variant,

        num_threads=args.threads
    )

    for _ in range(10):

        classifier.predict_tensor(tensor)

    times = []

    end_to_end_times = []

    for _ in range(args.iterations):

        result = classifier.predict_tensor(tensor)

        times.append(result["inference_ms"])

        start = time.perf_counter()

        classifier.predict_file(image_path)

        end_to_end_times.append(
            (time.perf_counter() - start) * 1000
        )

    results["models"][variant] = {

        "mean_inference_ms": float(
            np.mean(times)
        ),

        "median_inference_ms": float(
            np.median(times)
        ),

        "p95_inference_ms": float(
            np.percentile(times, 95)
        ),

        "mean_file_to_prediction_ms": float(
            np.mean(end_to_end_times)
        )
    }

    del classifier

print(json.dumps(results, indent=4))
