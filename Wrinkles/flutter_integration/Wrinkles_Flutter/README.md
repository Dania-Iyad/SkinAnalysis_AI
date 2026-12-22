# SmartMirror Wrinkles Flutter Integration V1

## 1. Purpose

This package supports integration of the experimental
Wrinkles component into the existing SmartMirror app.

Recipient: Omayma.

Model inference runs on Raspberry Pi 4.

The Flutter application receives structured results.
No model inference is performed in Flutter.

## 2. Package contents

Contracts:
    Original inference output contract.
    Current public JSON Schema.
    Flutter display policy.

Flutter:
    wrinkles_result.dart

Firebase:
    Proposed Firestore mapping.

Examples:
    Actual inference examples from CELL 151.
    Illustrative public JSON examples.

Tests:
    JSON contract test fixtures and results.
    Standalone Dart test script.
    Dart execution report.

Documentation:
    Technical reports.
    Integration limitations.
    Application verification checklist.

## 3. Package integrity

Keep the ZIP and its SHA256 sidecar together.

On Linux, verify the downloaded archive using:

    sha256sum -c ARCHIVE_NAME.zip.sha256

Replace ARCHIVE_NAME with the actual filename.

After extraction, run from the package root:

    sha256sum -c SHA256SUMS.txt

On Windows, SHA256 can be calculated using:

    Get-FileHash -Algorithm SHA256 PATH_TO_FILE

Compare the resulting digest with the supplied checksum.

## 4. Public result contract

The current release contains ten public fields.

    wrinkles_detected
    wrinkles_measure
    measurement_id
    measurement_unit
    result_status
    model_version
    model_variant
    inference_ms
    clinically_validated
    longitudinally_validated

The detection and measurement fields must remain null.

Clinical and longitudinal validation flags remain false.

The selected model is TFLITE_FLOAT32.

The model version is WRINKLES_V3_DETECTION_EXPERIMENTAL.

## 5. Supported statuses

NOT_VALIDATED:
    Analysis is experimental and not yet validated.

INVALID_INPUT:
    The provided input could not be processed.

INFERENCE_FAILED:
    Model execution could not be completed.

INVALID_MODEL_OUTPUT:
    The model produced an invalid output.

An absent result is an application-level unavailable
state, not a negative wrinkle detection.

## 6. Flutter integration

Copy Flutter/wrinkles_result.dart into an appropriate
model directory in the existing Flutter application.

Example:

    lib/models/wrinkles_result.dart

Use the existing API or Firestore result map.

Example parsing:

    final result = WrinklesResult.fromJson(
      Map<String, dynamic>.from(rawWrinklesResult),
    );

Handle FormatException and malformed or absent results
using the application's unavailable-result state.

Use result.displayMessageAr or result.displayMessageEn
according to the existing application language.

Do not convert null values using:

    wrinklesDetected ?? false
    wrinklesMeasure ?? 0

Those expressions would incorrectly turn unavailable
results into negative detections or zero measurements.

## 7. Dart tests

From the extracted package root:

    dart Tests/test_wrinkles_result.dart

The script uses only the Dart SDK.

No additional Dart packages are required.

See Tests/Dart_Test_Execution_Report.json for the
actual execution status in the preparation environment.

Passing standalone Dart tests does not establish
successful integration into the existing Flutter app.

## 8. Firestore integration

The proposed document path is:

    users/{uid}/skinAnalyses/{analysisId}

The proposed nested field is:

    wrinkles

This path is illustrative and has not been checked
against the existing SmartMirror Firebase database.

Do not create a new collection automatically.

Use the existing user identity, analysis identifier,
server timestamp and authenticated write workflow.

A trusted backend or authorized writer must validate
the public result before storage.

The client-side Dart parser is not a security boundary.

Review existing Firestore security rules to prevent
cross-user access and unauthorized changes.

Do not overwrite the existing Firebase rules without
reviewing the complete application structure.

No Firebase credentials are included.

## 9. Experimental diagnostics

Private experimental diagnostics may contain:

    experimental_wrinkles_detected
    experimental_foreground_pixels
    experimental_wiar_pct

These values are available only in explicitly enabled
private academic experimental mode on Raspberry Pi.

They are not validated public results.

Do not store the experimental_diagnostics object
inside the normal public Firestore result.

The strict public Dart model intentionally rejects
payloads containing experimental_diagnostics.

For a private academic demonstration, use a separate
explicitly labeled diagnostic view or the Raspberry Pi
test output.

The private diagnostic view is not implemented here.

## 10. Numerical measurement

WIAR_V1 is the predicted wrinkle foreground percentage
relative to the entire resized image.

It is not a validated measurement of:

    Wrinkle severity
    Wrinkle depth
    Wrinkle count
    Facial skin coverage
    Clinical improvement

Do not use it for longitudinal comparison.

Improvement tracking belongs to the application only
after an appropriate numerical measurement is validated
and a new integration contract is approved.

## 11. Privacy

Do not store raw facial images, segmentation masks,
probability maps or private diagnostic payloads in
the public Firestore result.

Preserve the existing QR login and authenticated user
workflow.

No facial recognition is required by this component.

## 12. Existing evidence and limitations

The selected model is experimental.

External regression involved 14 previously used images.

TP = 6, TN = 6, FP = 1, FN = 1.

Accuracy against user-provided labels was 85.71%.

This is not fresh independent validation.

Formal numerical and functional TFLite parity criteria
were not fully satisfied.

Actual Raspberry Pi LiteRT and camera verification
remain pending.

Firebase and Flutter integration have not been tested
against the actual application.

Dataset and model redistribution rights have not been
independently verified.

No production or medical deployment is approved.

## 13. Required handoff verification

Complete:

    Documentation/Flutter_Firebase_Verification_Checklist.json

Preserve the existing Skin Type and Pigmentation
integration behavior.

Do not modify the other model contracts as part of
this Wrinkles integration.
