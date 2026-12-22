# Smart Mirror Integration Guide

## Shared Runtime

Use the same virtual environment already prepared for
the Skin Type model.

Do not create a separate Pigmentation environment.

Do not upgrade or replace the locked runtime libraries
without project approval.

The original runtime configuration and ARM64 wheels
are included as verified reference artifacts.

## Input

One whole-face RGB image.

Shape after preprocessing: [1, 224, 224, 3].

Data type: Float32.

Pixel range: 0-255.

Direct bilinear resizing.

No external normalization, CLAHE, padding, facial
region segmentation or landmark-based processing.

## Execution

Load the Float32 model once during application startup.

Reuse the interpreter for sequential analysis requests.

Do not invoke the same interpreter concurrently.

Use the original CELL 81 inference implementation
for the established application integration contract.

The included run_pigmentation.py utility provides
an additional hardware-testing entry point.

Its diagnostic JSON is not the final Flutter/Firebase
application contract.

## Camera Integration

Pass the RGB frame from the shared camera pipeline.

Do not assume the camera color order.

Actual Picamera2 integration and LED capture quality
must be checked on the physical mirror.

## Output

Experimental binary melasma detection and an approximate
pigmentation index are available for development review.

Validated production fields remain unavailable until
the corresponding validation requirements are satisfied.

No improvement calculation is performed by this module.

## Privacy

Inference is local.

Do not save or display raw user photographs by default.

Do not upload raw camera images to Firebase.

No facial recognition or cloud inference is required.
