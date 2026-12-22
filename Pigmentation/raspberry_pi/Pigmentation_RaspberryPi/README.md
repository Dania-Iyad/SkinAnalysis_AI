# SmartMirror Pigmentation Raspberry Pi V1

Melasma Detection with Approximate Pigmentation Estimation.

## Target

- Raspberry Pi 4
- Raspberry Pi OS Trixie 64-bit
- ARM64 / aarch64
- Python 3.13.x
- LiteRT 2.4.0
- CPU
- Existing shared Skin Type virtual environment

## Step 1: Verify the package

From the extracted package directory:

    python3 tests/verify_package.py

## Step 2: Activate the existing shared environment

Use the environment already created for Skin Type.

Do not create a second environment.

## Step 3: Verify the runtime

    python tests/verify_runtime.py

If verification fails, stop and review the existing
environment before installing or changing anything.

## Step 4: Run the synthetic LiteRT smoke test

    python tests/smoke_test.py

## Step 5: Benchmark the primary model

    python tests/benchmark.py --warmup 10 --runs 100

## Step 6: Analyze a consented local image

    python src/run_pigmentation.py --image /path/to/image.jpg

## Offline installation reference

Only if the existing shared environment requires setup
and the project team approves it:

    python -m pip install --no-index --find-links=wheels_arm64 --require-hashes -r environment/requirements_raspberry_pi_hashed.txt

Do not run the installation command automatically.

## Model Selection

pigmentation_float32.tflite is PRIMARY.

pigmentation_float16_HOLD.tflite is not approved
for automatic deployment selection.

## Status

Development deployment package.

Actual Raspberry Pi and LiteRT execution must be
verified on physical hardware.

The pigmentation index is approximate and experimental.

See documentation/Model_Technical_Overview.md
and documentation/Integration_Guide.md.
