import sys
import json

from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "src"))

from run_pigmentation import PrimaryPigmentationRunner

def main():

    rng = np.random.default_rng(42)

    runner = PrimaryPigmentationRunner(
        num_threads=1
    )

    cases = {
        "square": (224, 224, 3),
        "portrait": (480, 320, 3),
        "landscape": (320, 480, 3),
        "odd_dimensions": (317, 509, 3)
    }

    results = []

    for name, shape in cases.items():

        rgb = rng.integers(
            0, 256, shape,
            dtype=np.uint8
        )

        result = runner.analyze_rgb(rgb)

        experimental = result["experimental"]

        assert isinstance(
            experimental["melasma_detected"],
            bool
        )

        probability = experimental[
            "classification_probability"
        ]

        assert -1e-6 <= probability <= 1 + 1e-6

        mi = experimental["pigmentation_index"]

        if mi is not None:

            assert np.isfinite(mi)

            assert 0 <= mi <= 100 + 1e-4

        assert result["model_variant"] == "Float32"

        assert result["runtime_backend"] == "LiteRT"

        assert result["pigmentation_measure"] is None

        results.append({
            "case": name,
            "inference_ms": result["inference_ms"],
            "passed": True
        })

    print(json.dumps({
        "test": "synthetic_litert_smoke_test",
        "cases": results,
        "passed": True,
        "accuracy_evaluation": False,
        "measurement_validation": False
    }, indent=2))

if __name__ == "__main__":

    main()
