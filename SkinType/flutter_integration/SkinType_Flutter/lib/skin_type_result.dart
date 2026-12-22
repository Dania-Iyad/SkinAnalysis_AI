import 'skin_type_constants.dart';

class SkinTypeResult {
  final String skinType;
  final int classIndex;
  final double confidence;
  final Map<String, double> probabilities;
  final String modelVariant;
  final double inferenceMs;
  final bool clinicallyValidated;

  SkinTypeResult._({
    required this.skinType,
    required this.classIndex,
    required this.confidence,
    required this.probabilities,
    required this.modelVariant,
    required this.inferenceMs,
    required this.clinicallyValidated,
  });

  factory SkinTypeResult.fromJson(
    Map<String, dynamic> json,
  ) {
    final type = json['skin_type'];

    if (type is! String ||
        !SkinTypeConstants.classes.contains(type)) {
      throw const FormatException('Invalid skin type');
    }

    final index = json['class_index'];

    if (index is! int ||
        index != SkinTypeConstants.classes.indexOf(type)) {
      throw const FormatException('Invalid class index');
    }

    final confidence = _probability(json['confidence']);

    final raw = json['probabilities'];

    if (raw is! Map) {
      throw const FormatException('Missing probabilities');
    }

    final probabilities = <String, double>{};

    for (final key in SkinTypeConstants.classes) {
      probabilities[key] = _probability(raw[key]);
    }

    final total = probabilities.values.fold<double>(
      0.0,
      (sum, value) => sum + value,
    );

    if ((total - 1.0).abs() > 0.001) {
      throw const FormatException('Invalid probability sum');
    }

    if ((probabilities[type]! - confidence).abs() > 0.001) {
      throw const FormatException('Confidence mismatch');
    }

    if (probabilities.values.any(
      (value) => value > confidence + 0.000001,
    )) {
      throw const FormatException('Prediction mismatch');
    }

    final variant = json['model_variant'];

    if (variant != 'float32' && variant != 'float16') {
      throw const FormatException('Unknown model variant');
    }

    final timing = json['inference_ms'];

    if (timing is! num ||
        !timing.isFinite ||
        timing < 0) {
      throw const FormatException('Invalid inference time');
    }

    final validated = json['clinically_validated'];

    if (validated is! bool) {
      throw const FormatException(
        'Missing clinical validation status',
      );
    }

    return SkinTypeResult._(
      skinType: type,
      classIndex: index,
      confidence: confidence,
      probabilities: Map.unmodifiable(probabilities),
      modelVariant: variant as String,
      inferenceMs: timing.toDouble(),
      clinicallyValidated: validated,
    );
  }

  static double _probability(dynamic value) {
    if (value is! num ||
        !value.isFinite ||
        value < 0 ||
        value > 1) {
      throw const FormatException('Invalid probability');
    }

    return value.toDouble();
  }

  String get englishName =>
      SkinTypeConstants.displayName(skinType);

  String get arabicName =>
      SkinTypeConstants.displayName(
        skinType,
        arabic: true,
      );

  double get confidencePercent => confidence * 100;

  Map<String, dynamic> toJson() => {
    'skin_type': skinType,
    'class_index': classIndex,
    'confidence': confidence,
    'probabilities': probabilities,
    'model_variant': modelVariant,
    'inference_ms': inferenceMs,
    'clinically_validated': clinicallyValidated,
  };
}
