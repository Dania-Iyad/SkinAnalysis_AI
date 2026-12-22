// SmartMirror Wrinkles Experimental V1
// Public integration contract only.
// No inference, medical advice or improvement calculations.

class WrinklesResult {
  final bool? wrinklesDetected;
  final double? wrinklesMeasure;
  final String measurementId;
  final String measurementUnit;
  final String resultStatus;
  final String modelVersion;
  final String modelVariant;
  final double? inferenceMs;
  final bool clinicallyValidated;
  final bool longitudinallyValidated;

  const WrinklesResult._({
    required this.wrinklesDetected,
    required this.wrinklesMeasure,
    required this.measurementId,
    required this.measurementUnit,
    required this.resultStatus,
    required this.modelVersion,
    required this.modelVariant,
    required this.inferenceMs,
    required this.clinicallyValidated,
    required this.longitudinallyValidated,
  });

  static const Set<String> allowedStatuses = {
    'NOT_VALIDATED',
    'INVALID_INPUT',
    'INFERENCE_FAILED',
    'INVALID_MODEL_OUTPUT',
  };

  static const Set<String> requiredFields = {
    'wrinkles_detected',
    'wrinkles_measure',
    'measurement_id',
    'measurement_unit',
    'result_status',
    'model_version',
    'model_variant',
    'inference_ms',
    'clinically_validated',
    'longitudinally_validated',
  };

  factory WrinklesResult.fromJson(
    Map<String, dynamic> json,
  ) {
    if (json.length != requiredFields.length ||
        !requiredFields.every(json.containsKey)) {
      throw const FormatException(
        'Invalid public wrinkles fields',
      );
    }

    if (json['wrinkles_detected'] != null ||
        json['wrinkles_measure'] != null) {
      throw const FormatException(
        'Validated results are unavailable in V1',
      );
    }

    if (json['clinically_validated'] != false ||
        json['longitudinally_validated'] != false) {
      throw const FormatException(
        'Unexpected validation status',
      );
    }

    final status = json['result_status'];

    if (status is! String ||
        !allowedStatuses.contains(status)) {
      throw const FormatException(
        'Unsupported wrinkles status',
      );
    }

    if (json['measurement_id'] != 'WIAR_V1' ||
        json['measurement_unit'] !=
            'percent_of_entire_image' ||
        json['model_version'] !=
            'WRINKLES_V3_DETECTION_EXPERIMENTAL' ||
        json['model_variant'] != 'TFLITE_FLOAT32') {
      throw const FormatException(
        'Unsupported model contract',
      );
    }

    final timing = json['inference_ms'];

    if (timing != null &&
        (timing is! num ||
            !timing.isFinite ||
            timing < 0)) {
      throw const FormatException(
        'Invalid inference timing',
      );
    }

    return WrinklesResult._(
      wrinklesDetected: null,
      wrinklesMeasure: null,
      measurementId: 'WIAR_V1',
      measurementUnit: 'percent_of_entire_image',
      resultStatus: status,
      modelVersion:
          'WRINKLES_V3_DETECTION_EXPERIMENTAL',
      modelVariant: 'TFLITE_FLOAT32',
      inferenceMs:
          timing == null ? null : (timing as num).toDouble(),
      clinicallyValidated: false,
      longitudinallyValidated: false,
    );
  }

  Map<String, dynamic> toJson() => {
    'wrinkles_detected': wrinklesDetected,
    'wrinkles_measure': wrinklesMeasure,
    'measurement_id': measurementId,
    'measurement_unit': measurementUnit,
    'result_status': resultStatus,
    'model_version': modelVersion,
    'model_variant': modelVariant,
    'inference_ms': inferenceMs,
    'clinically_validated': clinicallyValidated,
    'longitudinally_validated': longitudinallyValidated,
  };

  bool get canDisplayValidatedDetection => false;

  bool get canDisplayValidatedMeasurement => false;

  bool get canCalculateImprovement => false;

  bool get canTriggerMedicalRecommendation => false;

  bool get hasProcessingError =>
      resultStatus != 'NOT_VALIDATED';

  String get displayMessageEn {
    switch (resultStatus) {
      case 'INVALID_INPUT':
        return 'Unable to process the provided image.';
      case 'INFERENCE_FAILED':
        return 'Wrinkle analysis could not be completed.';
      case 'INVALID_MODEL_OUTPUT':
        return 'Wrinkle analysis result is unavailable.';
      default:
        return 'Wrinkle assessment is experimental '
            'and not yet validated.';
    }
  }

  String get displayMessageAr {
    switch (resultStatus) {
      case 'INVALID_INPUT':
        return 'تعذرت معالجة الصورة المدخلة.';
      case 'INFERENCE_FAILED':
        return 'تعذر إكمال تحليل التجاعيد.';
      case 'INVALID_MODEL_OUTPUT':
        return 'نتيجة تحليل التجاعيد غير متاحة.';
      default:
        return 'تحليل التجاعيد تجريبي وغير معتمد بعد.';
    }
  }
}
