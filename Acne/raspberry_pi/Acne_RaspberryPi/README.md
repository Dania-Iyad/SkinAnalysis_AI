# Smart Mirror — Acne Raspberry Pi Integration

## Project

Smart Mirror for Skin Analysis with Integrated Medical
Recommendation System and Mobile Application.

## Model

Candidate: ACNE_EXPERIMENTAL_CELL58_V1

Architecture: MobileNetV3Small + LightFPN

Format: TFLite Float32

Execution: CPU

Input: [1, 416, 416, 3], Float32 RGB, range 0–255.

## Preprocessing

- Whole-face input.
- EXIF orientation correction for files.
- RGB color space.
- Direct bilinear resize.
- Resize before Float32 conversion.
- Internal model preprocessing only.
- No external normalization.
- No padding, CLAHE, landmarks or face segmentation.
- No helper models.

## Frozen postprocessing

Detection threshold: 0.50

Counting threshold: 0.61

NMS IoU threshold: 0.10

Adaptive fallback: enabled.

The fallback retains the highest existing detection-eligible
box when no box reaches the counting threshold.

Do not fabricate boxes or apply artificial count caps.

## Application outputs

Exactly three fields:

    {
      "acne_detected": true,
      "acne_measure": 2,
      "acne_locations": [
        [120, 85, 135, 100],
        [210, 160, 228, 178]
      ]
    }

The example above is illustrative.

Coordinates are xyxy in original image pixels,
relative to the EXIF-corrected image or input camera frame.

A negative prediction is:

    {
      "acne_detected": false,
      "acne_measure": 0,
      "acne_locations": []
    }

A failure must raise an exception and be handled outside
the model. Never replace a failure with a negative result.

## Python integration

Import from the extracted package:

    from src.inference import AcneInference

    acne = AcneInference(
        num_threads=1,
        backend="litert"
    )

    result = acne.analyze_file("face.jpg")

Initialize once and reuse the interpreter.

For camera integration, use analyze_rgb or analyze_bgr.

The final CPU thread count is not locked.
Select it only after actual device benchmarking.

## Target environment

- Raspberry Pi 4
- Raspberry Pi OS Trixie 64-bit
- ARM64 / aarch64
- CPython 3.13.x
- LiteRT 2.4.0
- Existing unified Smart Mirror environment

See Environment/requirements_raspberry_pi.txt.

ARM64 wheels are not bundled because the approved
unified wheel resources were unavailable in Kaggle.

Use the previously approved shared environment.
Do not install alternative library versions without approval.

## Verified evidence

Kaggle validation parity: 178/178.

External conversion parity: 29/29.

Standalone interface tests: 18/18.

Validation presence accuracy: 99.44%.

Validation sensitivity: 100%.

Validation specificity: 98.88%.

Validation count MAE: 4.1742 lesions.

These results are not independent clinical validation.

## Known limitations

- False positives on some pigmentation and wrinkle images.
- Approximate lesion counting.
- Limited lesion localization accuracy.
- Independent generalization is not established.
- Whole-face presence and clinical image quality are
  not automatically verified by preprocessing.
- Actual Raspberry Pi and LiteRT verification are pending.
- No medical diagnosis, severity or subtype classification.
- No improvement calculation or lesion tracking.

## Privacy

Do not persist or upload raw face images.

Do not display the raw face image on the mirror.

The supplied reference fixtures are synthetic.

## Delivery status

Experimental integration package.

Final device and system acceptance remain pending.
