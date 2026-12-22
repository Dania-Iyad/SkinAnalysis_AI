"""Analyze a local whole-face image."""

from pathlib import Path
import sys
import argparse
import json

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from src.inference import AcneInference

parser = argparse.ArgumentParser()

parser.add_argument("image")

parser.add_argument(
    "--threads",
    type=int,
    choices=[1, 2, 4],
    default=1
)

args = parser.parse_args()

model = AcneInference(
    num_threads=args.threads,
    backend="litert"
)

try:

    result = model.analyze_file(args.image)

    print(json.dumps(result, indent=2))

except Exception as exc:

    print(
        f"Acne inference failed: {exc}",
        file=sys.stderr
    )

    raise SystemExit(1)
