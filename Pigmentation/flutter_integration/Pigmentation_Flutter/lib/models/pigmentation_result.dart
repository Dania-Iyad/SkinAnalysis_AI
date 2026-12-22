class PigmentationResult {
  final String schemaVersion;
  final String status;

  final String modelScope;
  final String modelVersion;
  final String modelVariant;

  final String? modelSha256;
  final String? configurationSha256;

  final bool? melasmaDetected;
  final double? approximatePigmentationIndex;

  final String? measurementType;
  final String? measurementUnit;
  final String? measurementVersion;

  final double? inferenceMs;

  const PigmentationResult({
    required this.schemaVersion,
    required this.status,
    required this.modelScope,
    required this.modelVersion,
    required this.modelVariant,
    this.modelSha256,
    this.configurationSha256,
    this.melasmaDetected,
    this.approximatePigmentationIndex,
    this.measurementType,
    this.measurementUnit,
    this.measurementVersion,
    this.inferenceMs,
  });

  bool get isExperimental => status == 'experimental';

  bool get isUnavailable => status == 'unavailable';

  bool get measurementValidated => false;

  bool get longitudinalComparisonValidated => false;

  bool get progressCalculationEnabled => false;

  bool get productionApproved => false;

  bool get clinicallyValidated => false;

  bool get canShowDevelopmentPreview =>
      isExperimental && melasmaDetected != null;

  bool get canCalculateImprovement => false;

  Map<String, dynamic> toJson() {
    return {
      'schemaVersion': schemaVersion,
      'status': status,
      'modelScope': modelScope,
      'modelVersion': modelVersion,
      'modelVariant': modelVariant,
      'modelSha256': modelSha256,
      'configurationSha256': configurationSha256,
      'pigmentationDetected': null,
      'pigmentationMeasure': null,
      'experimental': isExperimental
          ? {
              'melasmaDetected': melasmaDetected,
              'approximatePigmentationIndex':
                  approximatePigmentationIndex,
              'measurementType': measurementType,
              'measurementUnit': measurementUnit,
              'measurementVersion': measurementVersion,
            }
          : null,
      'inferenceMs': inferenceMs,
      'measurementValidated': false,
      'longitudinalComparisonValidated': false,
      'progressCalculationEnabled': false,
      'clinicallyValidated': false,
      'productionApproved': false,
    };
  }
}
