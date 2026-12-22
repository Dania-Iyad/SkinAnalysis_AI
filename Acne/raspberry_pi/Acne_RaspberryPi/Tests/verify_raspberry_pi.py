"""Run actual LiteRT verification on Raspberry Pi 4."""

from pathlib import Path
from datetime import datetime, timezone
import sys
import json
import hashlib
import time
import resource
import argparse

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "Environment"))

from check_environment import check_environment


def verify_integrity():

    for line in (
        ROOT / "SHA256SUMS.txt"
    ).read_text().splitlines():

        expected, relative = line.split("  ", 1)

        path = ROOT / relative

        actual = hashlib.sha256(
            path.read_bytes()
        ).hexdigest()

        if actual != expected:
            raise RuntimeError(
                f"SHA256 mismatch: {relative}"
            )


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--output",
        default="RaspberryPi_Verification_Report.json"
    )

    args = parser.parse_args()

    verify_integrity()

    environment = check_environment()

    if not environment["environment_pass"]:

        print(json.dumps(environment, indent=4))

        raise RuntimeError(
            "Locked environment verification failed."
        )

    import numpy as np
    import cv2

    from src.inference import (
        AcneInference,
        InferenceError
    )

    from src.preprocessing import (
        preprocess_file,
        load_image_rgb,
        PreprocessingError
    )

    reference_dir = ROOT / "Tests/Reference"

    references = json.loads(
        (
            reference_dir / "Reference_Results.json"
        ).read_text()
    )

    def boxes_match(a, b, tolerance):

        a = np.asarray(a).reshape(-1, 4)
        b = np.asarray(b).reshape(-1, 4)

        if len(a) != len(b):
            return False

        if not len(a):
            return True

        distances = np.max(
            np.abs(a[:, None] - b[None, :]),
            axis=2
        )

        edges = [
            np.flatnonzero(
                row <= tolerance
            ).tolist()
            for row in distances
        ]

        matched = {}

        def augment(left, seen):

            for right in edges[left]:

                if right in seen:
                    continue

                seen.add(right)

                if (
                    right not in matched
                    or augment(matched[right], seen)
                ):

                    matched[right] = left
                    return True

            return False

        return all(
            augment(i, set())
            for i in range(len(a))
        )

    def stats(values):

        return {
            "mean": float(np.mean(values)),
            "median": float(np.median(values)),
            "p95": float(np.percentile(values, 95)),
            "p99": float(np.percentile(values, 99))
        }

    results = []

    with np.load(
        reference_dir / "Reference_Tensors.npz",
        allow_pickle=False
    ) as raw:

        for threads in [1, 2, 4]:

            print(f"\nTesting {threads} CPU thread(s)")

            start = time.perf_counter_ns()

            model = AcneInference(
                num_threads=threads,
                backend="litert"
            )

            initialization_ms = (
                time.perf_counter_ns() - start
            ) / 1e6

            checks = []

            for i, reference in enumerate(references):

                path = (
                    reference_dir / reference["filename"]
                )

                tensor, meta = preprocess_file(path)

                logits, regression = model.predict_raw(
                    tensor
                )

                det = model.postprocess_raw(
                    logits,
                    regression
                )

                result = model.result_from_detections(
                    det, meta
                )

                expected = reference["result"]

                rgb = load_image_rgb(path)

                bgr = cv2.cvtColor(
                    rgb,
                    cv2.COLOR_RGB2BGR
                )

                scale = np.array([
                    416 / meta["original_width"],
                    416 / meta["original_height"],
                    416 / meta["original_width"],
                    416 / meta["original_height"]
                ])

                actual_boxes = np.asarray(
                    result["acne_locations"]
                ).reshape(-1, 4)

                expected_boxes = np.asarray(
                    expected["acne_locations"]
                ).reshape(-1, 4)

                check = {
                    "fixture": reference["filename"],

                    "preprocessing_exact": bool(
                        np.array_equal(
                            tensor[0],
                            raw["inputs"][i]
                        )
                    ),

                    "logits_parity": bool(
                        np.allclose(
                            logits,
                            raw["acne_logits"][i],
                            atol=0.001,
                            rtol=0.0001
                        )
                    ),

                    "regression_parity": bool(
                        np.allclose(
                            regression,
                            raw["box_regression"][i],
                            atol=0.001,
                            rtol=0.0001
                        )
                    ),

                    "presence_parity": (
                        result["acne_detected"]
                        == expected["acne_detected"]
                    ),

                    "count_parity": (
                        result["acne_measure"]
                        == expected["acne_measure"]
                    ),

                    "fallback_parity": (
                        bool(det["fallback"])
                        == reference["fallback"]
                    ),

                    "model_boxes_parity": boxes_match(
                        det["boxes"],
                        reference["boxes_416"],
                        0.1
                    ),

                    "application_boxes_parity": boxes_match(
                        actual_boxes * scale,
                        expected_boxes * scale,
                        0.1
                    ),

                    "file_rgb_bgr_parity": (
                        model.analyze_file(path)
                        == model.analyze_rgb(rgb)
                        == model.analyze_bgr(bgr)
                    )
                }

                check["pass"] = all(
                    value
                    for key, value in check.items()
                    if key != "fixture"
                )

                checks.append(check)

                print(
                    reference["filename"],
                    "PASS" if check["pass"] else "FAIL"
                )

            # Safe failure handling.

            invalid_tests = []

            for operation in [
                lambda: model.analyze_rgb(None),

                lambda: model.analyze_file(
                    reference_dir / "missing.jpg"
                ),

                lambda: model.analyze_bgr(
                    np.zeros(
                        (20, 20, 4),
                        dtype=np.uint8
                    )
                ),

                lambda: model.predict_raw(
                    np.zeros(
                        (1, 224, 224, 3),
                        dtype=np.float32
                    )
                )
            ]:

                rejected = False

                try:
                    operation()
                except (PreprocessingError, InferenceError):
                    rejected = True

                invalid_tests.append(rejected)

            # Warmup.

            paths = [
                reference_dir / x["filename"]
                for x in references
            ]

            for i in range(10):
                model.analyze_file(paths[i % len(paths)])

            timings = []
            stable = True

            baseline = {
                str(path): model.analyze_file(path)
                for path in paths
            }

            cpu_start = time.process_time()
            wall_start = time.perf_counter()

            for i in range(90):

                path = paths[i % len(paths)]

                result, timing = (
                    model.analyze_file_profiled(path)
                )

                timings.append(timing)

                stable = (
                    stable
                    and result == baseline[str(path)]
                )

            cpu_elapsed = (
                time.process_time() - cpu_start
            )

            wall_elapsed = (
                time.perf_counter() - wall_start
            )

            timing_summary = {
                key: stats([
                    item[key] for item in timings
                ])
                for key in timings[0]
            }

            thread_report = {
                "threads": threads,
                "initialization_ms": initialization_ms,
                "reference_checks": checks,
                "reference_parity_pass": all(
                    x["pass"] for x in checks
                ),
                "invalid_input_tests_pass": all(
                    invalid_tests
                ),
                "repeated_inference_stable": stable,
                "warmup_runs": 10,
                "measured_runs": 90,
                "timing_ms": timing_summary,

                "process_cpu_percent": (
                    cpu_elapsed / wall_elapsed * 100
                ),

                "process_peak_rss_mib": (
                    resource.getrusage(
                        resource.RUSAGE_SELF
                    ).ru_maxrss / 1024
                ),

                "memory_measurement_scope":
                    "CUMULATIVE_PROCESS_HIGH_WATER_MARK"
            }

            thread_report["pass"] = (
                thread_report["reference_parity_pass"]
                and thread_report["invalid_input_tests_pass"]
                and stable
            )

            results.append(thread_report)

            del model

    eligible = [
        item for item in results
        if item["pass"]
    ]

    fastest = min(
        eligible,
        key=lambda x: x["timing_ms"][
            "end_to_end_ms"
        ]["median"]
    ) if eligible else None

    report = {
        "timestamp_utc": datetime.now(
            timezone.utc
        ).isoformat(),

        "candidate_id":
            "ACNE_EXPERIMENTAL_CELL58_V1",

        "environment": environment,
        "backend": "LITERT",
        "package_integrity_pass": True,
        "reference_fixture_type": "SYNTHETIC",

        "thread_results": results,

        "automated_device_checks_pass": all(
            item["pass"] for item in results
        ),

        "fastest_eligible_threads": (
            fastest["threads"]
            if fastest else None
        ),

        "thread_count_locked": False,
        "real_face_parity_verified": False,
        "camera_integration_verified": False,
        "exif_orientation_device_test_verified": False,
        "unified_system_integration_verified": False,
        "final_model_approved": False
    }

    Path(args.output).write_text(
        json.dumps(
            report,
            indent=4,
            allow_nan=False
        ),
        encoding="utf-8"
    )

    print(json.dumps(report, indent=4))

    if not report["automated_device_checks_pass"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
