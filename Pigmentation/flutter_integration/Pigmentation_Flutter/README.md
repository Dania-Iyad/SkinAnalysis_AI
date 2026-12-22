# SmartMirror Pigmentation Flutter V1

Melasma Detection with Approximate Pigmentation Estimation.

## Purpose

Integrate structured Pigmentation results into
the Smart Mirror mobile application.

AI inference remains on Raspberry Pi.

## Contents

- Dart data model.
- Dart JSON parser.
- Proposed Firestore mapper.
- Original and adapted external model results.
- Python reference adapter.
- Python and Dart contract tests.
- Frozen model contract.
- Integration documentation.

## Verify Python contract

    python tests/test_contract.py

## Verify Dart code

From the package root:

    dart analyze lib
    dart tests/pigmentation_contract_test.dart

## Flutter integration

Copy the required lib files into the application.

Use the original CELL 81 JSON output contract.

Read documentation/Flutter_Integration_Guide.md.

## Firebase

The proposed document structure is provided under
firebase/.

No Firebase project was accessed.

No credentials or deployed security rules are included.

Coordinate the final schema with the complete
Smart Mirror application.

## Result interpretation

Binary melasma detection is the primary model task.

The numerical pigmentation estimate is approximate
and experimental.

Missing results remain null.

Progress calculation and production writes remain
disabled until the required validation and integration
approvals are completed.
