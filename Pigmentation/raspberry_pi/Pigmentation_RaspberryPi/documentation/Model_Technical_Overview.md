# Melasma Detection with Approximate Pigmentation Estimation

## Model Purpose

The primary objective is binary melasma detection:
determining whether melasma is present or absent.

A complementary segmentation branch provides
approximate localization and an experimental numerical
estimate of pigmentation extent.

## Technical Strengths

- Multi-task classification and segmentation architecture.
- Whole-image RGB processing without facial region division.
- Float32 TFLite deployment model.
- Local CPU inference designed for Raspberry Pi 4.
- Shared runtime configuration with the Skin Type model.
- Exact preprocessing tensor agreement in 21/21 tests.
- Successful shared-tensor execution in 8/8 Kaggle tests.
- Consistent detection and experimental index results
  across all nine external technical reproduction tests.

## External Technical Results

- Melasma group: detection in 4/4 images.
- Clear skin group: no detection in 3/3 images.
- Acne-only group: no detection in 2/2 images.
- Detection disagreements with CELL 81: zero.
- Maximum experimental MI difference: 0.0.

These are results from the nine selected external images,
not an independent population-level accuracy estimate.

## Output Interpretation

The classification branch supports the primary binary
melasma detection objective.

The segmentation branch supports approximate localization.

The experimental pigmentation index summarizes thresholded
segmentation activation across the full resized input.

It is not an exact percentage of affected facial skin,
a medical severity score or a validated longitudinal
improvement measurement.

## Deployment Status

Float32 is the selected primary model.

Float16 is retained as a HOLD alternative and must not
be automatically selected.

Actual Raspberry Pi execution and shared camera integration
are pending physical hardware testing.
