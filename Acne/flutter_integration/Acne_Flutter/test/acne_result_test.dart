import 'package:flutter_test/flutter_test.dart';

import '../lib/models/acne_result.dart';
import '../lib/models/acne_analysis_state.dart';

void main() {
  Map<String, dynamic> positive() => {
        'acne_detected': true,
        'acne_measure': 1,
        'acne_locations': [
          [10, 20, 30, 40],
        ],
      };

  Map<String, dynamic> negative() => {
        'acne_detected': false,
        'acne_measure': 0,
        'acne_locations': [],
      };

  test('Positive prediction', () {
    final result = AcneResult.fromJson(positive());

    expect(result.acneDetected, isTrue);
    expect(result.acneMeasure, 1);
    expect(result.acneLocations.length, 1);
  });

  test('Negative prediction', () {
    final result = AcneResult.fromJson(negative());

    expect(result.acneDetected, isFalse);
    expect(result.acneMeasure, 0);
    expect(result.acneLocations, isEmpty);
  });

  test('JSON round trip', () {
    final result = AcneResult.fromJson(positive());

    final decoded = AcneResult.fromJsonString(
      result.toJsonString(),
    );

    expect(decoded.toJson(), result.toJson());
  });

  test('Firestore round trip', () {
    final result = AcneResult.fromJson(positive());

    final stored = result.toFirestore();

    expect(
      (stored['acne_locations'] as List).first,
      isA<Map>(),
    );

    final decoded = AcneResult.fromFirestore(stored);

    expect(decoded.toJson(), result.toJson());
  });

  test('Reject count mismatch', () {
    final data = positive();
    data['acne_measure'] = 2;

    expect(
      () => AcneResult.fromJson(data),
      throwsFormatException,
    );
  });

  test('Reject inconsistent presence', () {
    final data = positive();
    data['acne_detected'] = false;

    expect(
      () => AcneResult.fromJson(data),
      throwsFormatException,
    );
  });

  test('Reject negative count', () {
    final data = negative();
    data['acne_measure'] = -1;

    expect(
      () => AcneResult.fromJson(data),
      throwsFormatException,
    );
  });

  test('Reject malformed box', () {
    final data = positive();
    data['acne_locations'] = [
      [1, 2, 3],
    ];

    expect(
      () => AcneResult.fromJson(data),
      throwsFormatException,
    );
  });

  test('Reject reversed box', () {
    final data = positive();
    data['acne_locations'] = [
      [30, 20, 10, 40],
    ];

    expect(
      () => AcneResult.fromJson(data),
      throwsFormatException,
    );
  });

  test('Reject nonfinite coordinates', () {
    final data = positive();
    data['acne_locations'] = [
      [double.nan, 20, 30, 40],
    ];

    expect(
      () => AcneResult.fromJson(data),
      throwsFormatException,
    );
  });

  test('Reject missing field', () {
    final data = positive();
    data.remove('acne_locations');

    expect(
      () => AcneResult.fromJson(data),
      throwsFormatException,
    );
  });

  test('Reject extra fields', () {
    final data = positive();
    data['severity'] = 'mild';

    expect(
      () => AcneResult.fromJson(data),
      throwsFormatException,
    );
  });

  test('Reject invalid presence type', () {
    final data = positive();
    data['acne_detected'] = 'true';

    expect(
      () => AcneResult.fromJson(data),
      throwsFormatException,
    );
  });

  test('Failed analysis has no result', () {
    const state = AcneAnalysisState.failed();

    expect(state.result, isNull);
    expect(state.hasResult, isFalse);
  });

  test('Pending analysis has no result', () {
    const state = AcneAnalysisState.pending();

    expect(state.result, isNull);
    expect(state.hasResult, isFalse);
  });

  test('Completed negative is not a failure', () {
    final state = AcneAnalysisState.completed(
      AcneResult.fromJson(negative()),
    );

    expect(state.hasResult, isTrue);
    expect(state.result!.acneDetected, isFalse);
  });
}
