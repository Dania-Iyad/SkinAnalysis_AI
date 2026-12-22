import '../models/pigmentation_result.dart';

class PigmentationParser {
  static const String modelVersion = 'V4_Epoch06';
  static const String modelVariant = 'Float32';

  static const String modelSha256 = 'ffeaa803bcb8b6d0743a146b4ef8eed3ff5f8242365de20a48c797f8cff2ee9a';

  static const String configurationSha256 = '0ee264836db986749f5813d6a4f09c6424c95fae824c36146ee69ca879437af4';

  static const String detectionKey = 'pigmentation_detected';

  static const String indexKey = 'pigmentation_measure';

  static const String measurementType = 'thresholded_soft_melasma_index';

  static const String measurementUnit = 'index_0_100';

  static const String measurementVersion = '1.0-experimental';

  static double? _readNumber(
    dynamic value, {
    required String name,
    double? maximum,
  }) {
    if (value == null) return null;

    if (value is! num) {
      throw FormatException('$name must be numeric');
    }

    final result = value.toDouble();

    if (!result.isFinite || result < 0) {
      throw FormatException('Invalid $name');
    }

    if (maximum != null && result > maximum) {
      throw FormatException('$name exceeds maximum');
    }

    return result;
  }

  static PigmentationResult fromRaw(
    Map<String, dynamic> raw,
  ) {
    if (raw['status'] !=
        'experimental_unvalidated_capture') {
      throw const FormatException(
        'Unexpected source status',
      );
    }

    if (raw['model_scope'] != 'melasma_focused' ||
        raw['configuration_id'] !=
            'MELASMA_V4_E06_EXP_V1') {
      throw const FormatException(
        'Unexpected model scope or configuration',
      );
    }

    if (raw['measurement_type'] != measurementType ||
        raw['measurement_unit'] != measurementUnit ||
        raw['measurement_version'] != measurementVersion) {
      throw const FormatException(
        'Unexpected measurement metadata',
      );
    }

    for (final flag in [
      'measurement_validated',
      'longitudinal_comparison_validated',
      'clinically_validated',
      'capture_quality_validated',
      'whole_face_verified',
      'production_approved',
    ]) {
      if (raw[flag] != false) {
        throw FormatException(
          'Unexpected validation flag: $flag',
        );
      }
    }

    if (raw['model_version'] != modelVersion ||
        raw['model_variant'] != modelVariant) {
      throw const FormatException('Unexpected model');
    }

    if (raw['pigmentation_detected'] != null ||
        raw['pigmentation_measure'] != null) {
      throw const FormatException(
        'Unexpected validated production result',
      );
    }

    final obj = raw['experimental_prediction'];

    if (obj is! Map) {
      throw const FormatException(
        'Missing experimental result',
      );
    }

    if (!obj.containsKey(detectionKey) ||
        !obj.containsKey(indexKey)) {
      throw const FormatException(
        'Required output field missing',
      );
    }

    final detected = obj[detectionKey];

    if (detected is! bool) {
      throw const FormatException(
        'Detection must be boolean',
      );
    }

    final index = _readNumber(
      obj[indexKey],
      name: 'Approximate pigmentation index',
      maximum: 100,
    );

    if (!detected && index != 0.0) {
      throw const FormatException(
        'Invalid negative detection index',
      );
    }

    if (detected && index == 0.0) {
      throw const FormatException(
        'Invalid positive detection index',
      );
    }

    final diagnostics = raw['diagnostics'];

    if (diagnostics is! Map) {
      throw const FormatException(
        'Missing diagnostics object',
      );
    }

    final inferenceMs = _readNumber(
      diagnostics['inference_ms'],
      name: 'Inference time',
    );

    return PigmentationResult(
      schemaVersion: '1.0-draft',
      status: 'experimental',
      modelScope: 'melasma_focused',
      modelVersion: modelVersion,
      modelVariant: modelVariant,
      modelSha256: modelSha256,
      configurationSha256: configurationSha256,
      melasmaDetected: detected,
      approximatePigmentationIndex: index,
      measurementType: measurementType,
      measurementUnit: measurementUnit,
      measurementVersion: measurementVersion,
      inferenceMs: inferenceMs,
    );
  }

  static PigmentationResult unavailable() {
    return const PigmentationResult(
      schemaVersion: '1.0-draft',
      status: 'unavailable',
      modelScope: 'melasma_focused',
      modelVersion: modelVersion,
      modelVariant: modelVariant,
    );
  }
}
