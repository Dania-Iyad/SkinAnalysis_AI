# Smart Mirror for Skin Analysis
## Wrinkles AI Component — Final Technical Documentation

Document version: V1
Component: Wrinkles
Release status: Experimental
Selected candidate: V3_EPOCH_002
Selected deployment format: TFLite Float32

---

# 1. Executive Summary

The Wrinkles component was developed for the Smart Mirror
for Skin Analysis with Integrated Medical Recommendation
System and Mobile Application.

Its intended purpose is to investigate automatic wrinkle
presence detection and a reproducible numerical measure
from a single whole-face RGB image.

Three experimental model versions were investigated.

V3_EPOCH_002 was selected for private academic experimental
continuation because of its detection-oriented development
results and improved external regression performance.

The selected model is not clinically validated.

The public detection and measurement fields remain null.

The model may be demonstrated using explicitly enabled
private experimental diagnostics.

No production or medical deployment is approved.

# 2. Project Scope and Requirements

The Wrinkles component is designed for local edge inference
on Raspberry Pi 4.

The Flutter application receives structured analysis results
and does not execute the AI model.

The component does not implement:

- Facial recognition.
- Facial region segmentation.
- Landmark-based facial segmentation.
- MediaPipe-based preprocessing.
- Cloud inference.
- Age, gender or ethnicity prediction.
- Skin age estimation.
- Wrinkle type classification.
- Wrinkle counting or lesion tracking.
- Physical wrinkle depth estimation.
- Clinical severity classification.
- Medical diagnosis.
- Improvement calculations.

Wrinkle segmentation is used to investigate predicted
wrinkle locations and foreground coverage.

It must not be confused with facial skin segmentation.

The addition of Wrinkles does not by itself authorize
replacement of another original SmartMirror component.

# 3. Dataset Research and Selection

Dataset research was conducted before model training.

The primary annotated source was DS01 FFHQ-Wrinkle.

Source repository:
https://github.com/labhai/ffhq-wrinkle-dataset

Associated research:
https://arxiv.org/abs/2408.10060

The dataset provides manually annotated wrinkle masks.

The source is associated with the FFHQ facial image dataset.

The DS01 dataset documentation declares CC BY-NC-SA 4.0.
Underlying image-level licensing must also be respected.

Image and model redistribution rights were not independently
cleared for unrestricted distribution.

The DS01 cleaning workflow identified 914 eligible paired
samples for experimental use.

The original group-based split was:

- Training: 640 images.
- Validation: 137 images.
- Test: 137 images.

The annotated DS01 samples were positive wrinkle examples.

Consequently, the original dataset did not provide confirmed
negative samples suitable for establishing true specificity.

DS21 Skin Problem MultiLabel was subsequently investigated
as a source of weak negative examples.

Source:
https://universe.roboflow.com/jeevika-k/skin-problem-multilabel-vwgqj-vks3z

The source classification label normal was not treated as
verified absence of wrinkles.

After technical screening and leakage-related exclusions,
157 weak negative samples were included experimentally.

Their split was:

- Training: 126 images.
- Validation: 31 images.

The resulting development datasets contained:

- Training: 766 images.
- Validation: 168 images.

Confirmed negative samples: zero.

DS22 FairFace was investigated during the proposed fresh
independent evaluation stage.

The limited quick audit did not establish suitability
for independent wrinkle evaluation.

The proposed additional 100-image evaluation was deferred
by the project owner.

This deferral does not establish that independent
evaluation is unnecessary.

# 4. Dataset Cleaning and Leakage Prevention

The cleaning workflow considered:

- File integrity and decoding.
- EXIF orientation.
- Image dimensions and format.
- Image and mask pairing.
- Binary mask validity.
- Exact duplicate detection.
- Perceptual duplicate detection.
- Cross-source overlap.
- Group-based splitting.
- Image quality screening.
- Label reliability.
- Preservation of original source files.

The split seed was 42.

The original DS01 test split was protected from training
and calibration.

Later reuse of previously evaluated samples constitutes
regression evidence rather than a new independent test.

Historical visual-review claims that were not supported
by verified image inspection must not be treated as
validated evidence.

CELL 118 explicitly corrected unsupported visual-review
claims affecting DS21 decisions.

Earlier DS01 visual-review limitations also remain relevant.

Technical screening does not establish clinical label
correctness, whole-face visibility or complete rights
clearance.

The historical reports preserve the original decisions,
corrections and unresolved limitations.

# 5. Frozen Preprocessing

The selected model uses the following input configuration:

- Input scope: Whole Face.
- Color space: RGB.
- Input shape: [1, 320, 320, 3].
- Input dtype: Float32.
- Pixel range: 0 to 255.
- Resize: Direct bilinear interpolation.
- External normalization: Disabled.
- Internal model preprocessing: Enabled.
- File input: EXIF orientation correction.
- Camera input: Explicit RGB or BGR adapter.

No padding, CLAHE, facial ROI extraction, landmark
segmentation or external beauty filtering is used.

Training masks are resized separately using the frozen
mask preprocessing procedure.

The deployed inference module does not independently
verify whole-face visibility.

Image-quality diagnostics do not represent validated
acceptance thresholds.

# 6. Model Architecture

Architecture identifier: ARCH_C.

The architecture uses a MobileNetV3Small encoder with
internal preprocessing and a lightweight segmentation
decoder.

The architecture includes a separable convolutional
bottleneck and progressive decoder stages.

The model has 1,113,841 parameters.

The model produces a single-channel wrinkle probability
map with shape [1, 320, 320, 1].

The output is Float32 with probabilities in [0, 1].

The model is a semantic segmentation model rather than
a conventional image-level binary classifier.

Experimental binary detection is derived from the
predicted foreground pixel count.

The exact frozen architecture and preprocessing references
are preserved in the model configuration and historical
training artifacts.

# 7. Model Development History

## 7.1 Version 1

V1 established the initial wrinkle segmentation baseline
using the annotated DS01 dataset.

The frozen segmentation threshold was approximately 0.98.

The positive-only DS01 test evaluation reported:

- Macro Dice: approximately 0.5073.
- Micro Dice: approximately 0.5131.
- IoU: approximately 0.3457.

The model predicted wrinkles for all 14 external
regression images.

Against the user-provided external labels:

- TP: 7.
- TN: 0.
- FP: 7.
- FN: 0.
- Accuracy: 50.00%.

This exposed the need to investigate negative examples
and detection-oriented calibration.

## 7.2 Version 2

V2 incorporated weak negative samples from DS21.

The frozen V2 candidate was epoch 12.

The frozen segmentation threshold was approximately
0.997488.

The positive-only test evaluation reported:

- Macro Dice: approximately 0.5031.
- Micro Dice: approximately 0.5102.
- IoU: approximately 0.3423.

External regression results:

- TP: 7.
- TN: 1.
- FP: 6.
- FN: 0.
- Accuracy: 57.14%.

V2 reduced false positives compared with V1 but did
not sufficiently resolve the detection problem.

## 7.3 Version 3

V3 investigated balanced sampling of positive and weak
negative training examples.

The training initialization was based on the selected
V2 weights.

The experimental protocol included:

- Batch size: 8.
- Positive samples per batch: 4.
- Weak negative samples per batch: 4.
- Initial learning rate: 0.00001.
- Optimizer: Adam.
- Maximum planned epochs: 15.
- Early stopping patience: 5.
- Learning-rate reduction patience: 3.
- Frozen batch normalization layers.
- Positive-sample augmentation only.

Training stopped after eight epochs.

The final experimental candidate was not selected
simply because it was the last epoch.

Candidate selection was based on the subsequent
detection-oriented development evaluation.

# 8. Detection-Oriented Calibration

The development calibration considered 22 candidates
from the V1, V2 and V3 experiments.

The evaluation used 168 development images:

- 137 positive annotated images.
- 31 weak negative images.
- Zero confirmed negative images.

The calibration considered 39,600 candidate and
threshold combinations.

The selected candidate was V3_EPOCH_002.

The selected configuration was:

- Probability threshold: float32(0.07).
- Exact threshold: 0.07000000029802322.
- Foreground threshold: 300 pixels.
- Total resized image pixels: 102400.

Development results:

- Positive detections: 127/137.
- Positive sensitivity: 92.70%.
- Weak negative rejection: 31/31.
- Weak negative rejection rate: 100%.
- Proxy balanced accuracy: 96.35%.
- Ungated macro Dice: approximately 0.4822.
- Gated macro Dice: approximately 0.4508.

The weak negative rejection rate must not be presented
as validated clinical specificity.

The required segmentation Dice gate was not satisfied
by the selected detection-first candidate.

The candidate was accepted only for experimental use.

# 9. External Regression Evaluation

The same previously used 14 external images were
evaluated against user-provided labels.

Seven images were labeled positive and seven negative.

Model | TP | TN | FP | FN | Accuracy
--- | --- | --- | --- | --- | ---
V1 | 7 | 0 | 7 | 0 | 50.00%
V2 | 7 | 1 | 6 | 0 | 57.14%
V3 | 6 | 6 | 1 | 1 | 85.71%

V3 improved external regression accuracy by approximately
28.57 percentage points compared with V2.

V3 reduced false positives from six to one, while
introducing one false negative.

V3 external sensitivity and specificity against the
provided labels were both 85.71%.

These values are descriptive regression metrics.

They do not establish population-level accuracy,
clinical validity or independent generalization.

The small sample size, repeated evaluation, unverified
independence and possible near-duplicate relationships
limit interpretation.

# 10. Experimental Numerical Measurement

Measurement identifier: WIAR_V1.

WIAR means the predicted wrinkle foreground percentage
relative to the entire resized image.

The experimental calculation is:

WIAR = 100 * foreground_pixels / 102400

The denominator is the entire image, not the valid
facial skin area.

WIAR is not equivalent to:

- Physical wrinkle depth.
- Wrinkle count.
- Clinical wrinkle severity.
- Facial skin coverage.
- Skin age.
- Validated longitudinal improvement.

The numerical measurement has not been validated.

The public wrinkles_measure field therefore remains null.

# 11. TFLite Conversion

The selected Keras model was converted to TFLite Float32
and TFLite Float16 variants.

An initial conversion encountered invalid numerical
outputs associated with the resource-variable conversion
path.

A frozen concrete-function conversion approach was
subsequently used.

The Float32 model size is 4,480,176 bytes.

The Float16 model size is 2,339,208 bytes.

Both variants retain Float32 input and output interfaces.

Synthetic inference verification was completed.

Synthetic success alone does not establish real-image
parity or target-device compatibility.

# 12. Real-Image TFLite Parity

The formal parity evaluation used 182 images:

- 168 development images.
- 14 external regression images.

Keras Float32, TFLite Float32 and TFLite Float16
were evaluated.

Float32 versus Keras:

- Detection agreement: 182/182.
- Maximum probability difference: approximately 0.000291.
- Two mask pixels differed across the evaluated images.
- Maximum foreground count difference: one pixel.

Float16 versus Keras:

- Detection agreement: 181/182.
- Maximum probability difference: approximately 0.658814.
- 1740 mask pixels differed.
- Maximum foreground count difference: 24 pixels.

Neither TFLite variant satisfied all formal numerical
and functional parity criteria.

The original criteria were not relaxed or waived.

Float32 was selected for experimental technical
continuation with the documented parity failures.

Float16 was excluded from deployment.

# 13. Performance Benchmark

The Kaggle CPU benchmark evaluated one, two and four
inference threads.

A total of 420 timed inferences were completed.

Median inference times:

Threads | Median inference time
--- | ---
1 | 20.55 ms
2 | 11.94 ms
4 | 9.79 ms

Median end-to-end times:

Threads | Median end-to-end time
--- | ---
1 | 36.28 ms
2 | 29.65 ms
4 | 26.84 ms

The benchmark used TensorFlow Lite test fallback on
Kaggle, not the target ARM64 LiteRT runtime.

These timings must not be reported as Raspberry Pi
performance measurements.

Process peak RSS was influenced by the broader
execution environment.

It is not an isolated model memory requirement.

Four threads remain an exploratory performance
candidate.

The deployed module defaults to one thread until
physical hardware benchmarking is completed.

# 14. Locked Deployment Environment

Target hardware: Raspberry Pi 4.

Operating system: Raspberry Pi OS Trixie 64-bit.

Architecture: ARM64 / aarch64.

Python: CPython 3.13.x.

Python ABI: cp313.

Accelerator: CPU.

Runtime: LiteRT 2.4.0.

The shared SmartMirror virtual environment is preserved.

Locked Python dependencies:

Package | Version
--- | ---
ai-edge-litert | 2.4.0
numpy | 2.1.3
opencv-contrib-python | 4.14.0.94
pillow | 13.0.0
flatbuffers | 25.12.19
ml-dtypes | 0.7.0
protobuf | 7.36.2
tqdm | 4.70.1
typing-extensions | 4.16.0
backports-strenum | 1.2.8

TensorFlow and PyTorch are not required on the target.

The original ten ARM64 wheels were preserved and
statically verified.

The original archive bytes were unavailable because
the Kaggle source was already extracted.

Operating-system packages and camera access still
require physical target verification.

# 15. Deployment Software

The deployment software includes:

- Frozen preprocessing module.
- Deployment preprocessing adapter.
- Reusable inference engine.
- Locked model configuration.
- TFLite Float32 model.
- Explicit experimental-mode isolation.
- Error handling.
- Package integrity verification.

The inference engine supports file, RGB-array and
BGR-camera-frame input.

The interpreter is reused across inference requests.

The production-target scripts explicitly disable
the Kaggle TensorFlow Lite fallback.

The module does not upload facial images or perform
cloud inference.

# 16. Output Contract

Current public output:

    wrinkles_detected: null
    wrinkles_measure: null
    measurement_id: WIAR_V1
    measurement_unit: percent_of_entire_image
    result_status: NOT_VALIDATED
    model_version: WRINKLES_V3_DETECTION_EXPERIMENTAL
    model_variant: TFLITE_FLOAT32
    inference_ms: measured runtime or null
    clinically_validated: false
    longitudinally_validated: false

Current supported statuses:

- NOT_VALIDATED.
- INVALID_INPUT.
- INFERENCE_FAILED.
- INVALID_MODEL_OUTPUT.

Null is an unavailable or unvalidated result.

It must not be converted to false or zero.

Private experimental diagnostics may include:

- experimental_wrinkles_detected.
- experimental_foreground_pixels.
- experimental_wiar_pct.

Private diagnostics must be explicitly enabled and
clearly labeled as experimental.

They must not populate validated public fields or
trigger medical recommendations or improvement tracking.

# 17. Integration Testing

The deployment integration evaluation exercised
14 external images through file, RGB and BGR APIs.

The evaluation included 56 real-image inferences.

Input validation, invalid output handling, runtime
failure handling and closed-engine behavior were tested.

The integration tests preserved the public null
output contract.

The Flutter integration package subsequently passed
51 JSON Schema test cases.

Fourteen actual public examples and fourteen private
examples were checked.

Private diagnostic payloads were rejected by the
strict public JSON Schema.

The Dart SDK was unavailable in Kaggle.

Dart compilation and execution remain pending.

Actual Flutter and Firebase integration have not
been verified.

# 18. Shahd Hardware Handoff

The Raspberry Pi package contains:

- Selected TFLite Float32 model.
- Frozen preprocessing and inference source.
- Model-specific locked configuration.
- Original shared runtime configuration.
- Ten ARM64 wheels.
- Installation instructions.
- Hardware verification scripts.
- Technical evidence.
- SHA256 manifest.

The archive contains 111 files.

The archive CRC and all internal SHA256 checks passed.

The archive is prepared for private academic hardware
testing, not approved production deployment.

The package contains case-sensitive Config and config
directories and must be extracted on Linux.

Target test scripts require execution on the actual
Raspberry Pi.

Formal target parity remains a separate pending task.

# 19. Omayma Application Handoff

The Flutter integration package contains:

- Original output contract.
- Public JSON Schema.
- Dart result model.
- Proposed Firestore mapping.
- Public JSON examples.
- Integration test fixtures.
- Dart test script.
- Display policy.
- Integration checklist.

The archive contains 24 files.

The archive CRC and all internal SHA256 checks passed.

The Firestore mapping is proposed and must be adapted
to the existing authenticated application structure.

The package does not contain Firebase credentials,
Python runtime libraries or the AI model.

No actual Firebase security rules were modified.

# 20. Privacy and Security

The Wrinkles component does not require facial
recognition.

The existing QR authentication workflow is preserved.

Raw facial images, masks and probability maps must
not be stored in the public result document.

Private experimental diagnostics must not be written
into the normal public Firestore result.

The client-side Dart parser is not a security boundary.

Trusted writer validation and user-isolated Firestore
access must be verified during application integration.

# 21. Limitations

The following limitations remain unresolved:

1. No confirmed negative development dataset.
2. Weak negative labels are not verified absence labels.
3. Fresh independent evaluation was deferred.
4. The selected segmentation Dice gate was not satisfied.
5. Formal numerical TFLite parity failed.
6. Formal functional TFLite parity failed.
7. Binary detection is not independently validated.
8. WIAR is not a validated numerical measurement.
9. Whole-face visibility is not independently verified.
10. Image-quality acceptance thresholds are not validated.
11. Some historical visual-review claims were unsupported.
12. Dataset and model redistribution rights remain unresolved.
13. Actual ARM64 LiteRT execution remains unverified.
14. Actual Raspberry Pi performance remains unmeasured.
15. Physical camera integration remains unverified.
16. Actual Flutter and Firebase integration remain unverified.
17. Dart compilation and execution remain pending.
18. Clinical and longitudinal validity are not established.

These limitations must remain visible in academic
reporting and demonstrations.

# 22. Future Work

Recommended future work includes:

- Independent evaluation with confirmed positive and
  confirmed negative whole-face images.
- Independent label review.
- Verified visual dataset auditing.
- Dataset rights and attribution review.
- Evaluation across skin tones and lighting conditions.
- Investigation of small wrinkle region sensitivity.
- Validated measurement development.
- Target LiteRT numerical and functional parity.
- Raspberry Pi thread and memory benchmarking.
- Camera color-order and mirror-lighting verification.
- Flutter and Firebase integration verification.

Any retraining, threshold modification, preprocessing
change or production promotion requires a separately
approved experimental protocol.

# 23. Final Engineering Decision

Selected candidate: V3_EPOCH_002.

Selected variant: TFLITE_FLOAT32.

Current acceptance scope:

PRIVATE ACADEMIC EXPERIMENTAL USE.

The model is frozen for experimental technical
continuation.

The software preparation and delivery packaging
stages have been completed.

The hardware and application integration stages
remain pending.

Validated binary detection: unavailable.

Validated numerical measurement: unavailable.

Clinical validation: not completed.

Longitudinal validation: not completed.

Production approval: false.

Deployment approval: false.

# 24. Evidence and Reproducibility

The Evidence directory contains selected original
machine-readable technical evidence.

The Cell_Reports directory contains discovered
historical final reports.

Historical_Report_Registry.json records report
locations, checksums and reported statuses.

Critical_Evidence_Registry.json records the original
locations and SHA256 digests of critical evidence.

The original reports take precedence over rounded
summary values in this document.

Historical report collection does not imply that
every historical cell or original raw dataset archive
is available.

The final project backup is prepared separately.

# 25. References

FFHQ-Wrinkle dataset:
https://github.com/labhai/ffhq-wrinkle-dataset

Associated wrinkle segmentation research:
https://arxiv.org/abs/2408.10060

DS21 Skin Problem MultiLabel:
https://universe.roboflow.com/jeevika-k/skin-problem-multilabel-vwgqj-vks3z

FairFace:
https://github.com/joojs/fairface

Internal evidence:
SmartMirror Wrinkles historical CELL reports,
frozen configurations, evaluation records,
deployment reports and delivery package reports.

External source licensing and bibliographic details
require final independent review before publication.

# Appendix A. Final Delivery Artifacts

## Shahd

- cell: 153
- recipient: Shahd
- zip_filename: SmartMirror_Wrinkles_RaspberryPi_V1_20261202T170413_438926Z.zip
- zip_sha256: dc854ffa616a009717e230eb79262e29b5d9a4266bf4a0a84df892fd8311c6f2
- zip_size_bytes: 98190612
- package_files: 111
- package_status: FINALIZED_FOR_PRIVATE_ACADEMIC_HARDWARE_TESTING
- production_approved: False
- deployment_approved: False

## Omayma

- cell: 154
- recipient: Omayma
- zip_filename: SmartMirror_Wrinkles_Flutter_V1_20261202T171048_746153Z.zip
- zip_sha256: 9bb5527dbeba8e2a120be59fa6df5bcac8365d48058ad681b520ff336f46380c
- zip_size_bytes: 22737
- package_files: 24
- package_status: FINALIZED_FOR_PRIVATE_ACADEMIC_INTEGRATION
- production_approved: False
- deployment_approved: False
