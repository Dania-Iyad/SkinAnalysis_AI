
from pathlib import Path
import argparse
import csv
import json
import hashlib
import importlib.util
import sys
import time
import numpy as np

from ai_edge_litert.interpreter import Interpreter

BASE = Path(__file__).resolve().parent

parser = argparse.ArgumentParser()

parser.add_argument(
    "--package",
    required=True,
    help="Path to original Raspberry Pi deployment package"
)

args = parser.parse_args()

PACKAGE = Path(args.package).resolve()

config = json.loads(
    (BASE / "test_config.json").read_text()
)

CLASSES = config["classes"]
TOLERANCE = config["probability_tolerance"]

def sha256_file(path):
    h = hashlib.sha256()

    with path.open("rb") as f:
        for chunk in iter(
            lambda: f.read(1024 * 1024), b""
        ):
            h.update(chunk)

    return h.hexdigest()

model_path = (
    PACKAGE / "models" / config["model_name"]
)

preprocessing_path = (
    PACKAGE / "src" / "preprocessing.py"
)

assert model_path.is_file()
assert preprocessing_path.is_file()

assert sha256_file(model_path) == config["model_sha256"], (
    "Model SHA256 mismatch"
)

assert (
    sha256_file(preprocessing_path)
    == config["preprocessing_sha256"]
), "Preprocessing SHA256 mismatch"

sys.path.insert(0, str(PACKAGE / "src"))

spec = importlib.util.spec_from_file_location(
    "approved_preprocessing",
    preprocessing_path
)

preprocessing = importlib.util.module_from_spec(spec)
spec.loader.exec_module(preprocessing)

preprocess_image_file = (
    preprocessing.preprocess_image_file
)

interpreter = Interpreter(
    model_path=str(model_path),
    num_threads=config["num_threads"]
)

interpreter.allocate_tensors()

input_info = interpreter.get_input_details()[0]
output_info = interpreter.get_output_details()[0]

assert list(input_info["shape"]) == config["input_shape"]
assert input_info["dtype"] == np.float32

with (BASE / "sample_manifest.csv").open(
    newline="", encoding="utf-8"
) as f:
    samples = list(csv.DictReader(f))

with (BASE / "kaggle_reference_predictions.csv").open(
    newline="", encoding="utf-8"
) as f:
    reference = {
        row["sample_id"]: row
        for row in csv.DictReader(f)
    }

assert len(samples) == config["sample_count"]
assert len(reference) == config["sample_count"]

records = []

print("=" * 70)
print("RASPBERRY PI PREDICTION PARITY TEST")
print("=" * 70)

# Warm-up inference

warmup = preprocess_image_file(
    BASE / samples[0]["image_path"]
)

interpreter.set_tensor(
    input_info["index"], warmup
)

for _ in range(5):
    interpreter.invoke()

# Test all samples

for sample in samples:

    sample_id = sample["sample_id"]
    image_path = BASE / sample["image_path"]

    assert sha256_file(image_path) == sample["sha256"]

    x = preprocess_image_file(image_path)

    assert x.shape == (1, 224, 224, 3)
    assert x.dtype == np.float32
    assert np.isfinite(x).all()
    assert x.min() >= 0 and x.max() <= 255

    tensor_sha = hashlib.sha256(
        np.ascontiguousarray(x).tobytes()
    ).hexdigest()

    interpreter.set_tensor(
        input_info["index"], x
    )

    start = time.perf_counter()

    interpreter.invoke()

    inference_ms = (
        time.perf_counter() - start
    ) * 1000

    probs = interpreter.get_tensor(
        output_info["index"]
    ).reshape(-1)

    assert probs.shape == (3,)
    assert np.isfinite(probs).all()
    assert np.all(probs >= 0)
    assert np.all(probs <= 1)
    assert np.isclose(probs.sum(), 1.0, atol=1e-4)

    prediction = CLASSES[int(np.argmax(probs))]

    ref = reference[sample_id]

    ref_probs = np.array([
        float(ref["tflite_prob_dry"]),
        float(ref["tflite_prob_normal"]),
        float(ref["tflite_prob_oily"])
    ])

    max_diff = float(
        np.max(np.abs(probs - ref_probs))
    )

    agreement = (
        prediction == ref["tflite_prediction"]
    )

    tensor_match = (
        tensor_sha == ref["input_tensor_sha256"]
    )

    records.append({
        "sample_id": sample_id,
        "ground_truth": sample["ground_truth"],
        "keras_prediction": ref["keras_prediction"],
        "kaggle_tflite_prediction": ref["tflite_prediction"],
        "raspberry_pi_prediction": prediction,
        "raspberry_pi_confidence": float(probs.max()),
        "pi_prob_dry": float(probs[0]),
        "pi_prob_normal": float(probs[1]),
        "pi_prob_oily": float(probs[2]),
        "prediction_agreement": agreement,
        "input_tensor_sha256": tensor_sha,
        "input_tensor_hash_match": tensor_match,
        "max_probability_difference": max_diff,
        "within_tolerance": max_diff <= TOLERANCE,
        "correct": prediction == sample["ground_truth"],
        "inference_ms": inference_ms
    })

    print(
        f"{sample_id:12s} | "
        f"Kaggle: {ref['tflite_prediction']:6s} | "
        f"Pi: {prediction:6s} | "
        f"Diff: {max_diff:.8f} | "
        f"{'MATCH' if agreement else 'MISMATCH'}"
    )

# Generate final summary

total = len(records)

agreement_count = sum(
    r["prediction_agreement"] for r in records
)

correct_count = sum(
    r["correct"] for r in records
)

tensor_matches = sum(
    r["input_tensor_hash_match"] for r in records
)

max_difference = max(
    r["max_probability_difference"]
    for r in records
)

times = np.array([
    r["inference_ms"] for r in records
])

summary = {
    "total_samples": total,
    "prediction_agreement": agreement_count,
    "agreement_percentage": agreement_count / total * 100,
    "correct_predictions": correct_count,
    "sample_accuracy": correct_count / total * 100,
    "exact_input_tensor_matches": tensor_matches,
    "maximum_probability_difference": max_difference,
    "mean_max_probability_difference": float(
        np.mean([
            r["max_probability_difference"]
            for r in records
        ])
    ),
    "probability_tolerance": TOLERANCE,
    "mean_inference_ms": float(times.mean()),
    "median_inference_ms": float(np.median(times)),
    "p95_inference_ms": float(np.percentile(times, 95)),
    "model_sha256": sha256_file(model_path),
    "parity_pass": bool(
        agreement_count == total
        and max_difference <= TOLERANCE
    )
}

results_dir = BASE / "raspberry_pi_results"

results_dir.mkdir(exist_ok=False)

with (results_dir / "raspberry_pi_predictions.csv").open(
    "w", newline="", encoding="utf-8"
) as f:

    writer = csv.DictWriter(
        f, fieldnames=list(records[0].keys())
    )

    writer.writeheader()
    writer.writerows(records)

(results_dir / "raspberry_pi_summary.json").write_text(
    json.dumps(summary, indent=4),
    encoding="utf-8"
)

print("\n" + "=" * 70)
print("FINAL RASPBERRY PI SUMMARY")
print("=" * 70)

print(json.dumps(summary, indent=4))

print(
    "\nPARITY:",
    "PASS" if summary["parity_pass"] else "FAIL"
)

print("\nResults saved to:", results_dir)
