# Smart Mirror Flutter Integration V1

## Purpose

This package provides the proposed mobile application
integration contract for Skin Type Classification.

The Raspberry Pi runs the AI model.
Flutter reads analysis results from Firestore.

Flutter does not need TensorFlow, LiteRT, OpenCV,
MediaPipe, Python or TFLite model files.

## 1. Configure Firebase

Create or select the team's Firebase project.

Enable Firebase Authentication and Cloud Firestore.

Install compatible dependencies:

    flutter pub add firebase_core
    flutter pub add firebase_auth
    flutter pub add cloud_firestore

Configure the project using FlutterFire CLI:

    flutterfire configure

Initialize Firebase before using the repository.

The generated firebase_options.dart is project-specific
and is not included in this package.

Commit the resolved pubspec.lock for the application.

## 2. Copy Dart files

Copy the supplied lib files into the application's lib folder.

Copy the example widgets into an appropriate application folder.

Update relative imports to match the final project structure.

Copy the supplied test into the application's test folder.

## 3. Firestore structure

    users/{uid}/analyses/{analysisId}

Each document represents one analysis session.

Skin type results are stored under skinType.

Unavailable model results remain null.

Use Firestore server timestamps for createdAt.

The sample JSON timestamp is illustrative only.
Convert it to an actual Firestore Timestamp when testing.

## 4. Security

The Flutter client reads only the authenticated user's analyses.

AI result writes must come from a trusted backend.

Do not place service account credentials in Flutter.

The Raspberry Pi upload mechanism and QR session
authorization must be designed and verified separately.

Merge the example Firestore rules with the existing project rules.
Do not replace unrelated application rules.

Test authorization using the Firebase Emulator Suite.

The example rules are not a complete production security policy.

## 5. Mock testing

The examples directory contains artificial JSON results.

They are not actual predictions from human skin images.

Use them to build and test the interface before
the Raspberry Pi connection is available.

## 6. Reading results

Use SkinTypeRepository.watchLatestAnalysis()
to listen for the newest analysis session.

Use SkinTypeRepository.watchHistory()
to display the user's analysis history.

Use SkinTypeRepository.watchAnalysis(id)
to listen for a specific session.

Create subscriptions after Firebase initialization
and authentication.

Dispose or recreate subscriptions when the user signs out
or changes accounts.

## 7. Run Flutter tests

    flutter pub get
    flutter analyze
    flutter test

The Dart files and unit tests are provided as integration
source code. They have not been compiled or executed
in the actual Flutter application.

## 8. Display requirements

Supported skin types:

- dry
- normal
- oily

Confidence is a model score, not diagnostic accuracy.

Do not present confidence as a medical certainty.

The original Keras independent test accuracy was 71.43%.

Float32 TFLite validation accuracy was 73.36%.

## 9. Future model integration

Acne, redness and pigmentation have reserved nullable fields.

Their final internal structures are not defined yet.

Do not invent counts, severity levels or medical recommendations.

The unified schema will be finalized when all model
outputs and recommendation rules are available.
