# SmartMirror Wrinkles Raspberry Pi V1

## 1. Package scope

This package contains the selected experimental Wrinkles
model for private academic demonstration.

It is not a clinically validated or production-approved model.

Dataset and model redistribution rights have not been
independently verified. Do not publish or redistribute
the package outside the authorized project team.

## 2. Package contents

- Models: selected Float32 TFLite model.
- Source: frozen preprocessing and inference modules.
- Config: model-specific locked inference configuration.
- config: original shared runtime configuration.
- environment: original pinned requirements and checksums.
- wheels_arm64: ten original verified Python wheels.
- Tests: target hardware verification scripts.
- Documentation: technical evidence and limitations.

Config and config are distinct directories.

Extract on a case-sensitive Linux filesystem.
Do not merge these directories on Windows.

## 3. Shared environment

Use the same SmartMirror virtual environment as Skin Type
and Pigmentation.

Activate the existing environment using its actual path.

Example:

    source /actual/shared/venv/bin/activate

Verify the selected Python executable:

    which python
    python --version
    uname -m

The required target is Python 3.13.x and aarch64.

Do not install ARM64 wheels on Kaggle or Windows.

## 4. Package verification

From the extracted package root:

    python Tests/verify_package.py

## 5. Dependency installation

If the existing shared environment already matches all
locked versions, do not reinstall its packages.

If packages are missing, coordinate with the project
environment maintainer before modifying the shared runtime.

The original offline wheelhouse can be used with:

    python -m pip install --no-index --find-links wheels_arm64 --require-hashes -r environment/requirements_raspberry_pi_hashed.txt

Then run:

    python -m pip check
    python Tests/verify_environment.py

Do not use pip upgrade or install unpinned replacements.

The original system requirements are available in:

    environment/system_requirements.json

Native libraries and OS-managed camera dependencies
must be checked on the physical Raspberry Pi.

Python wheels are included, but operating-system packages
are not included as offline deb files.

Picamera2 access from the existing shared virtual
environment must be verified without silently replacing
the environment or changing its locked dependencies.

## 6. LiteRT smoke test

    python Tests/test_litert_inference.py

The default test uses a temporary synthetic image.

It does not validate wrinkle detection accuracy.

TensorFlow fallback is explicitly disabled.

## 7. Real image inference

    python Tests/test_litert_inference.py --image /actual/image.jpg

Use a consented whole-face image captured under
appropriate mirror lighting.

The module does not independently verify whole-face
visibility or validated image-quality thresholds.

## 8. Experimental demonstration

    python Tests/test_litert_inference.py --image /actual/image.jpg --experimental

The public fields remain null.

Private diagnostics are available only in explicitly
enabled experimental mode.

Never send experimental diagnostics to the normal
medical recommendation or improvement tracking pipeline.

## 9. Performance benchmark

Run separately for 1, 2 and 4 threads:

    python Tests/test_litert_inference.py --image /actual/image.jpg --threads 1 --runs 30 --report pi_threads1.json

    python Tests/test_litert_inference.py --image /actual/image.jpg --threads 2 --runs 30 --report pi_threads2.json

    python Tests/test_litert_inference.py --image /actual/image.jpg --threads 4 --runs 30 --report pi_threads4.json

Compare inference time, end-to-end time and process RSS.

Process peak RSS is not isolated model memory.

One thread is the current module default, not a formally
selected Raspberry Pi performance optimum.

## 10. Camera test

    python Tests/test_camera.py --report pi_camera.json

Verify Picamera2 and camera system dependencies first.

The test uses RGB888 capture and the BGR inference API.

Confirm physical red/blue channel order using a color
reference before accepting the camera integration.

No captured image is saved by this test.

Camera capture success alone does not establish clinical
validity, lighting suitability or real mirror readiness.

## 11. Model input

- Whole Face RGB
- Direct bilinear resize
- Shape: [1, 320, 320, 3]
- Float32
- Pixel range: 0 to 255
- Internal model preprocessing
- EXIF correction for file input
- No external normalization
- No padding
- No CLAHE
- No facial ROI segmentation
- No landmark-based segmentation
- No cloud inference

The original shared runtime includes YuNet and LBF
capabilities for other project components. The Wrinkles
module does not use them.

## 12. Frozen postprocessing

Probability threshold: float32(0.07)
Exact threshold: 0.07000000029802322

Foreground pixel threshold: 300
Total resized image pixels: 102400

Experimental detection:

    foreground_pixels >= 300

Experimental WIAR:

    100 * foreground_pixels / 102400

WIAR measures predicted foreground relative to the entire
resized image, not valid facial skin area.

It is not a validated severity, depth, wrinkle count,
clinical measurement or improvement indicator.

## 13. Output contract

Public result:

    wrinkles_detected = null
    wrinkles_measure = null
    result_status = NOT_VALIDATED

The model does not produce validated medical advice.

Invalid inputs, inference failures and invalid model
outputs must not be converted into valid negative results.

## 14. Existing evidence

External regression: 14 previously used images.

TP = 6
TN = 6
FP = 1
FN = 1

Accuracy against user-provided labels: 85.71%.

This is exploratory regression evidence, not fresh
independent validation.

Float32 preserved binary detection agreement across
182 evaluated images.

However, the formal numerical and functional parity
criteria were not fully satisfied.

The Float16 alternative was excluded from deployment.

Kaggle inference used TensorFlow Lite test fallback,
not the exact target LiteRT 2.4.0 runtime.

## 15. Pending verification

- Actual ARM64 package installation.
- Actual LiteRT execution.
- Target numerical and functional parity.
- Raspberry Pi performance.
- Native system dependencies.
- Physical camera and color order.
- Mirror lighting and real mirror integration.
- Fresh independent validation.
- Validated numerical measurement.
- Redistribution rights verification.

No deployment or production approval is implied.
