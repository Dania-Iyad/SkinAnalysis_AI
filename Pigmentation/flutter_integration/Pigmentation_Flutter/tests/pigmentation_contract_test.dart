import 'dart:convert';
import 'dart:io';

import '../lib/services/pigmentation_parser.dart';

import '../lib/services/pigmentation_firestore_mapper.dart';

void check(bool condition, String message) {
  if (!condition) {
    throw StateError(message);
  }
}

void expectFailure(
  void Function() action,
  String message,
) {
  bool rejected = false;

  try {
    action();
  } catch (_) {
    rejected = true;
  }

  check(rejected, message);
}

bool deepEqual(dynamic a, dynamic b) {
  if (a is Map && b is Map) {
    if (a.length != b.length) return false;

    for (final key in a.keys) {
      if (!b.containsKey(key)) return false;

      if (!deepEqual(a[key], b[key])) return false;
    }

    return true;
  }

  if (a is List && b is List) {
    if (a.length != b.length) return false;

    for (var i = 0; i < a.length; i++) {
      if (!deepEqual(a[i], b[i])) return false;
    }

    return true;
  }

  return a == b;
}

void main() {
  final raw = jsonDecode(
    File(
      'examples/Original_CELL81_Results.json',
    ).readAsStringSync(),
  ) as List;

  final expected = jsonDecode(
    File(
      'examples/Adapted_External_Results.json',
    ).readAsStringSync(),
  ) as List;

  check(raw.length == 9, 'Expected nine raw results');

  check(
    expected.length == 9,
    'Expected nine adapted results',
  );

  for (var i = 0; i < raw.length; i++) {
    final source = Map<String, dynamic>.from(
      raw[i]['result'] as Map,
    );

    final result = PigmentationParser.fromRaw(source);

    check(
      deepEqual(result.toJson(), expected[i]['result']),
      'JSON parity failed for ${raw[i]["image_id"]}',
    );

    check(
      !result.canCalculateImprovement,
      'Progress must remain disabled',
    );

    check(
      !result.productionApproved,
      'Production must remain unapproved',
    );

    final payload =
        PigmentationFirestoreMapper.developmentPayload(
      result,
    );

    check(
      payload.length == 1 &&
          payload.containsKey('pigmentation'),
      'Unexpected Firestore fields',
    );

    expectFailure(
      () {
        PigmentationFirestoreMapper.productionPayload(
          result,
        );
      },
      'Production write must be blocked',
    );

    stdout.writeln(
      '${raw[i]["image_id"]}: PASS',
    );
  }

  final unavailable = PigmentationParser.unavailable();

  check(
    unavailable.melasmaDetected == null,
    'Unavailable detection must be null',
  );

  check(
    unavailable.approximatePigmentationIndex == null,
    'Unavailable index must be null',
  );

  final invalid = Map<String, dynamic>.from(
    raw.first['result'] as Map,
  );

  invalid['model_variant'] = 'Float16';

  expectFailure(
    () {
      PigmentationParser.fromRaw(invalid);
    },
    'Float16 HOLD must be rejected',
  );

  final path = PigmentationFirestoreMapper.analysisPath(
    userId: 'test_user',
    analysisId: 'test_analysis',
  );

  check(
    path == 'users/test_user/analyses/test_analysis',
    'Invalid proposed Firestore path',
  );

  expectFailure(
    () {
      PigmentationFirestoreMapper.analysisPath(
        userId: 'invalid/user',
        analysisId: 'test_analysis',
      );
    },
    'Invalid document identifier accepted',
  );

  stdout.writeln('DART CONTRACT TESTS: PASS');
}
