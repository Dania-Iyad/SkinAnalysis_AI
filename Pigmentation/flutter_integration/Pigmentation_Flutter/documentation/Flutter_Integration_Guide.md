# Flutter Integration Guide

## 1. Import the module

Copy the provided lib/models and lib/services files
into the Flutter project while preserving imports.

## 2. Receive the Raspberry Pi JSON

The original CELL 81 inference contract is the
source of truth for this adapter.

Do not substitute the separate CELL 86 hardware
diagnostic runner without reviewing its JSON mapping.

Decode the received JSON:

    final raw = jsonDecode(responseBody)
        as Map<String, dynamic>;

    final result = PigmentationParser.fromRaw(raw);

## 3. Development preview

    if (result.canShowDevelopmentPreview) {
      final detected = result.melasmaDetected;
      final estimate =
          result.approximatePigmentationIndex;
    }

Suggested English labels:

    Melasma detected
    Melasma not detected
    Approximate pigmentation index
    Result unavailable

Suggested Arabic labels:

    تم رصد مؤشرات الكلف
    لم يتم رصد مؤشرات الكلف
    مؤشر التصبغات التقريبي
    النتيجة غير متاحة

Show the index as an index value, not a percentage.

The development preview must be clearly distinguished
from an approved production result.

## 4. Missing results

If analysis fails, use:

    final result = PigmentationParser.unavailable();

Missing detection is null, not false.

Missing numerical measurement is null, not zero.

## 5. Firestore

The proposed mapper returns only the pigmentation
field payload.

Coordinate the final document structure with the
other three model owners.

Do not write production records until the complete
integration and security rules are approved.

## 6. Progress tracking

The Flutter application owns the future improvement
calculation.

This package does not enable it because longitudinal
comparability of the index has not been validated.

Future comparison must require compatible model,
measurement version, capture conditions and valid
baseline/current values.

Do not calculate improvement using unavailable
measurements or a zero baseline.

## 7. Recommendations

The Pigmentation module does not generate medical
prescriptions, severity categories or diagnoses.

Recommendations are handled by the unified
recommendation system.

## 8. Privacy

Do not receive or store raw face photographs
as part of this module's result payload.
