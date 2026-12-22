import '../models/pigmentation_result.dart';

class PigmentationFirestoreMapper {
  static String analysisPath({
    required String userId,
    required String analysisId,
  }) {
    if (userId.isEmpty ||
        analysisId.isEmpty ||
        userId.contains('/') ||
        analysisId.contains('/')) {
      throw const FormatException(
        'Invalid Firestore document identifier',
      );
    }

    return 'users/$userId/analyses/$analysisId';
  }

  // Produces a proposed field payload only.
  // Does not write to Firebase.
  static Map<String, dynamic> developmentPayload(
    PigmentationResult result,
  ) {
    return {
      'pigmentation': result.toJson(),
    };
  }

  // Production writes require separate approval.
  static Map<String, dynamic> productionPayload(
    PigmentationResult result,
  ) {
    throw StateError(
      'Production integration is not approved',
    );
  }
}
