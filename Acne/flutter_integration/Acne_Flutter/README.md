# Smart Mirror — Acne Flutter Integration

## Model identity

Candidate: ACNE_EXPERIMENTAL_CELL58_V1

Model format: TFLite Float32

AI execution: Raspberry Pi only

Application: Flutter

Result storage: Firebase Firestore

## Official model output

The model returns exactly three fields:

    {
      "acne_detected": true,
      "acne_measure": 1,
      "acne_locations": [
        [10, 20, 30, 40]
      ]
    }

The example above is illustrative.

Actual model prediction examples are provided separately
in the examples directory.

## Field meanings

acne_detected:
    Boolean prediction of visible active acne presence.

acne_measure:
    Approximate number of visible active acne lesions.

acne_locations:
    Bounding boxes for internal verification.

Each bounding box contains:

    [x1, y1, x2, y2]

Coordinates refer to the original input image pixels
after EXIF correction, or to the original camera frame.

The origin is the top-left corner.

## Consistency requirements

- Count must be a nonnegative integer.
- Count must equal the number of bounding boxes.
- Presence must equal count greater than zero.
- Coordinates must be finite and nonnegative.
- Every box must have positive width and height.

## Negative result

    {
      "acne_detected": false,
      "acne_measure": 0,
      "acne_locations": []
    }

This is a model prediction, not proof of healthy skin.

## Failed analysis

Failure is represented at the application level:

    {
      "acneStatus": "failed",
      "acne": null
    }

Never convert a failure into false, zero and an empty list.

## Firestore compatibility

Firestore does not support arrays directly nested in arrays.

The original model JSON uses arrays of coordinates.

Firestore storage uses an array of maps:

    {
      "acne_locations": [
        {
          "x1": 10,
          "y1": 20,
          "x2": 30,
          "y2": 40
        }
      ]
    }

This is a storage representation change only.
The model output contract remains unchanged.

## Proposed document path

    users/{userId}/analyses/{analysisId}

Use the existing approved application schema if different.

The authenticated backend should update only the Acne
fields of the existing analysis document.

Do not overwrite Skin Type, Pigmentation, Redness,
Wrinkles or other analysis fields.

## Security

- Firebase Authentication is required.
- Users must not access other users' analyses.
- Trusted backend components write model predictions.
- Do not expose service-account credentials in Flutter.
- Do not store or upload raw face images.
- Do not deploy the proposed security rules without review.

## Model limitations

This is an experimental model.

Some pigmentation, wrinkles and other skin features
may produce false-positive acne predictions.

Lesion counting is approximate.
Bounding box localization accuracy is limited.

Independent generalization and clinical validation
have not been established.

Do not present the result as a medical diagnosis.

## Excluded features

This package does not implement:

- AI inference in Flutter
- Acne severity classification
- Acne subtype classification
- Improvement percentage
- Lesion tracking
- Medical diagnosis
- Raw face image display

## Verification status

Python contract and storage conversion checks are
performed during packaging.

Dart compilation, Flutter unit tests, Firebase security
rules and live integration require the existing
Flutter application environment.

No Firebase credentials are included.
