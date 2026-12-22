# Melasma Detection with Approximate Pigmentation Estimation

## Primary objective

Binary melasma detection determines whether melasma
is present or absent.

## Secondary objective

The segmentation branch provides approximate
localization and a complementary numerical estimate
of pigmentation extent.

## Technical strengths

- Combined classification and segmentation architecture.
- Whole-image RGB processing.
- Local Float32 TFLite inference.
- Shared Raspberry Pi runtime architecture.
- Structured results suitable for mobile integration.
- No cloud inference or facial recognition.
- No raw face photographs required by Flutter.

## External technical results

The selected external development examples produced:

- Melasma detection in 4/4 melasma images.
- No detection in 3/3 clear-skin images.
- No detection in 2/2 acne-only images.
- Exact detection and index reproduction across
  all nine external technical tests.

These results describe the selected development
examples and are not a population-level accuracy claim.

## Numerical estimate

The experimental index summarizes thresholded
segmentation activation across the full resized input.

It provides an approximate numerical estimate,
not an exact percentage of affected facial skin.

The model does not calculate improvement between sessions.

## Deployment

Float32 is the selected primary model.

Float16 remains on HOLD.

The Flutter package does not execute the AI model.
