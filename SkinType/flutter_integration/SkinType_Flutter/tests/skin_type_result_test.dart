import 'package:flutter_test/flutter_test.dart';

import '../lib/skin_type_result.dart';

Map<String, dynamic> validResult() => {
  'skin_type': 'oily',
  'class_index': 2,
  'confidence': 0.85,
  'probabilities': {
    'dry': 0.05,
    'normal': 0.10,
    'oily': 0.85,
  },
  'model_variant': 'float32',
  'inference_ms': 2.5,
  'clinically_validated': false,
};

void main() {
  test('Parses valid skin type result', () {
    final result = SkinTypeResult.fromJson(validResult());

    expect(result.skinType, 'oily');
    expect(result.classIndex, 2);
    expect(result.confidencePercent, closeTo(85, 0.001));
    expect(result.arabicName, 'بشرة دهنية');
    expect(result.clinicallyValidated, false);
  });

  test('Rejects unknown skin type', () {
    final data = validResult();
    data['skin_type'] = 'combination';

    expect(
      () => SkinTypeResult.fromJson(data),
      throwsFormatException,
    );
  });

  test('Rejects invalid confidence', () {
    final data = validResult();
    data['confidence'] = 1.5;

    expect(
      () => SkinTypeResult.fromJson(data),
      throwsFormatException,
    );
  });

  test('Rejects invalid class mapping', () {
    final data = validResult();
    data['class_index'] = 0;

    expect(
      () => SkinTypeResult.fromJson(data),
      throwsFormatException,
    );
  });

  test('Rejects missing probabilities', () {
    final data = validResult();
    data.remove('probabilities');

    expect(
      () => SkinTypeResult.fromJson(data),
      throwsFormatException,
    );
  });

  test('Rejects invalid probability sum', () {
    final data = validResult();

    data['probabilities'] = {
      'dry': 0.50,
      'normal': 0.10,
      'oily': 0.85,
    };

    expect(
      () => SkinTypeResult.fromJson(data),
      throwsFormatException,
    );
  });

  test('Supports JSON round trip', () {
    final original = SkinTypeResult.fromJson(validResult());
    final restored = SkinTypeResult.fromJson(original.toJson());

    expect(restored.toJson(), original.toJson());
  });
}
