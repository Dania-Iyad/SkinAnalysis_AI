# START HERE — Omayma

## Smart Mirror Acne Integration

This package provides the application-side integration
for the experimental Acne model.

No AI model or Python runtime is required in Flutter.

## Step 1 — Review the output contract

Read:

    config/Acne_Output_Contract.json

## Step 2 — Copy the Dart files

Copy the supplied lib files into the existing Flutter
project, preserving their relative structure.

Do not replace unrelated application files.

## Step 3 — Check existing dependencies

The integration uses:

    flutter
    firebase_core
    firebase_auth
    cloud_firestore

For tests:

    flutter_test

Reuse the versions already approved in the existing app.
No new dependency versions are imposed by this package.

## Step 4 — Coordinate with Shahd

Agree on the authenticated analysis ID, Firestore path,
acneStatus field and the trusted result-writing component.

The supplied Firestore schema is a proposal.

The Python storage adapter converts model output into
Firestore-compatible data. Share it with the trusted
mirror/backend integration owner if needed.

## Step 5 — Integrate the result service

Use:

    lib/services/acne_firestore_service.dart

## Step 6 — Display the result

Use or adapt:

    lib/widgets/acne_result_card.dart

The supplied widget is optional.

## Step 7 — Run the tests

Copy the test file into the existing Flutter project.

    flutter analyze
    flutter test test/acne_result_test.dart

## Step 8 — Verify live integration

Use a Firebase test project or emulator first.

Confirm that:

- Users can only read their own analyses.
- Positive and negative results display correctly.
- Failed and pending analyses are not shown as negative.
- Other skin model results are not overwritten.
- No raw face image is uploaded or displayed.
- Authentication changes dispose or recreate result streams.

Flutter execution and Firebase integration are pending
Omayma's verification.
