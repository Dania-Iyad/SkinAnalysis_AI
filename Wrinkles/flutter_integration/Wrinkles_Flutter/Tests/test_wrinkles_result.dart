import 'dart:convert';
import 'dart:io';

import '../Flutter/wrinkles_result.dart';

void require(bool condition, String message) {
  if (!condition) {
    throw StateError(message);
  }
}

void main() {
  final file = File.fromUri(
    Platform.script.resolve(
      'Public_Contract_Test_Cases.json',
    ),
  );

  final cases = jsonDecode(
    file.readAsStringSync(),
  ) as List<dynamic>;

  int passed = 0;

  for (final item in cases) {
    final test = item as Map<String, dynamic>;

    final name = test['name'] as String;
    final expected = test['expected_valid'] as bool;
    final payload = test['payload'];

    bool accepted = false;
    WrinklesResult? result;

    if (payload is Map<String, dynamic>) {
      try {
        result = WrinklesResult.fromJson(payload);
        accepted = true;
      } on FormatException {
        accepted = false;
      }
    }

    require(
      accepted == expected,
      'Unexpected validation result: $name',
    );

    if (result != null) {
      require(
        result.wrinklesDetected == null,
        'Detection must remain null',
      );

      require(
        result.wrinklesMeasure == null,
        'Measurement must remain null',
      );

      require(
        !result.canCalculateImprovement,
        'Improvement must remain disabled',
      );

      require(
        !result.canTriggerMedicalRecommendation,
        'Medical recommendations must remain disabled',
      );

      require(
        !result.canDisplayValidatedDetection,
        'Validated detection must remain disabled',
      );

      require(
        !result.canDisplayValidatedMeasurement,
        'Validated measurement must remain disabled',
      );

      final serialized = result.toJson();

      require(
        serialized.length == payload.length &&
        payload.keys.every(
          (key) => serialized.containsKey(key) &&
                   serialized[key] == payload[key],
        ),
        'Round-trip mismatch: $name',
      );
    }

    passed++;
    stdout.writeln('PASS: $name');
  }

  stdout.writeln(
    'Dart contract tests: $passed/${cases.length} PASS',
  );
}
