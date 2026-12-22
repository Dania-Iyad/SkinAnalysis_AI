import sys
import json
import time
import argparse
import resource

from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "src"))

from run_pigmentation import PrimaryPigmentationRunner

from pigmentation_preprocessing import preprocess_rgb

def current_rss_mib():

    for line in Path("/proc/self/status").read_text().splitlines():

        if line.startswith("VmRSS:"):

            return int(line.split()[1]) / 1024

    return None

def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--warmup",
        type=int,
        default=10
    )

    parser.add_argument(
        "--runs",
        type=int,
        default=100
    )

    args = parser.parse_args()

    assert args.warmup >= 0

    assert args.runs > 0

    baseline_rss = current_rss_mib()

    start = time.perf_counter()

    runner = PrimaryPigmentationRunner(
        num_threads=1
    )

    initialization_ms = (
        time.perf_counter() - start
    ) * 1000

    allocated_rss = current_rss_mib()

    rng = np.random.default_rng(42)

    rgb = rng.integers(
        0, 256,
        (480, 640, 3),
        dtype=np.uint8
    )

    tensor, quality = preprocess_rgb(rgb)

    cold_result = runner.infer_tensor(tensor)

    for _ in range(args.warmup):

        runner.infer_tensor(tensor)

    inference_times = []

    end_to_end_times = []

    rss_samples = []

    cpu_start = time.process_time()

    wall_start = time.perf_counter()

    for _ in range(args.runs):

        start = time.perf_counter()

        result = runner.infer_tensor(tensor)

        elapsed_ms = (
            time.perf_counter() - start
        ) * 1000

        inference_times.append(
            result["inference_ms"]
        )

        end_to_end_times.append(elapsed_ms)

        rss = current_rss_mib()

        if rss is not None:

            rss_samples.append(rss)

    wall_seconds = (
        time.perf_counter() - wall_start
    )

    cpu_seconds = (
        time.process_time() - cpu_start
    )

    report = {
        "model": "Float32",
        "backend": "LiteRT",
        "threads": 1,
        "warmup_runs": args.warmup,
        "timed_runs": args.runs,
        "initialization_and_allocation_ms": initialization_ms,
        "cold_inference_ms": cold_result["inference_ms"],
        "inference_mean_ms": float(
            np.mean(inference_times)
        ),
        "inference_median_ms": float(
            np.median(inference_times)
        ),
        "inference_p95_ms": float(
            np.percentile(inference_times, 95)
        ),
        "inference_p99_ms": float(
            np.percentile(inference_times, 99)
        ),
        "inference_max_ms": float(
            np.max(inference_times)
        ),
        "tensor_to_result_mean_ms": float(
            np.mean(end_to_end_times)
        ),
        "baseline_process_rss_mib": baseline_rss,
        "allocated_process_rss_mib": allocated_rss,
        "mean_process_rss_mib": (
            float(np.mean(rss_samples))
            if rss_samples
            else None
        ),
        "peak_process_rss_mib": (
            resource.getrusage(
                resource.RUSAGE_SELF
            ).ru_maxrss / 1024
        ),
        "process_cpu_percent": (
            100 * cpu_seconds / wall_seconds
        ),
        "model_only_memory_measurement": False,
        "camera_included": False,
        "preprocessing_included_in_timed_runs": False,
        "performance_acceptance_threshold_defined": False
    }

    print(
        json.dumps(
            report,
            indent=2,
            allow_nan=False
        )
    )

if __name__ == "__main__":

    main()
