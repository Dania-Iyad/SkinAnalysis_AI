# START HERE — Shahd

## Smart Mirror Acne Model

This package contains the experimental Acne model
and its standalone Raspberry Pi inference runtime.

No training or conversion is required.

## Step 1 — Extract

Extract the ZIP and open the Acne_Shahd_RaspberryPi directory.

## Step 2 — Activate the existing environment

Activate the unified Smart Mirror Python environment
already used by the other models.

Do not create a new conflicting virtual environment.

Do not install TensorFlow.

## Step 3 — Verify package integrity

From the package directory:

    sha256sum -c SHA256SUMS.txt

## Step 4 — Verify the environment

    python Environment/check_environment.py

Stop if any requirement fails.

The environment checker does not install or modify packages.

## Step 5 — Run actual Raspberry Pi verification

    python Tests/verify_raspberry_pi.py

The script uses LiteRT, not TensorFlow.

It creates RaspberryPi_Verification_Report.json.

Send this report to Dania.

## Step 6 — Analyze a local face image

    python Examples/analyze_image.py /path/to/face.jpg

Use a valid whole-face image.

## Step 7 — Integrate with the camera

Read Examples/camera_integration.py.

Use the existing camera and LED pipeline.
Confirm the actual RGB/BGR channel order.

## Step 8 — Complete manual verification

Complete the remaining checks in:

    Docs/Shahd_RaspberryPi_Acceptance_Checklist.json

The automated synthetic tests do not replace real-face,
EXIF, camera or complete system verification.

## Important

The model is experimental.

Actual Raspberry Pi verification remains pending
until Shahd executes and documents the tests.
