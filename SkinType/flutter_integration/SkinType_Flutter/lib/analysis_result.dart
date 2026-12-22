import 'package:cloud_firestore/cloud_firestore.dart';
import 'skin_type_result.dart';

class AnalysisResult {
  final String id;
  final String userId;
  final DateTime? createdAt;
  final String status;
  final SkinTypeResult? skinType;

  final Map<String, dynamic>? acne;
  final Map<String, dynamic>? redness;
  final Map<String, dynamic>? pigmentation;
  final Map<String, dynamic>? recommendations;

  const AnalysisResult({
    required this.id,
    required this.userId,
    required this.createdAt,
    required this.status,
    required this.skinType,
    this.acne,
    this.redness,
    this.pigmentation,
    this.recommendations,
  });

  factory AnalysisResult.fromFirestore(
    DocumentSnapshot<Map<String, dynamic>> document,
  ) {
    final data = document.data();

    if (data == null) {
      throw const FormatException('Missing analysis data');
    }

    if (data['schemaVersion'] != 1) {
      throw const FormatException('Unsupported schema version');
    }

    final userId = data['userId'];
    final status = data['status'];
    final timestamp = data['createdAt'];

    if (userId is! String || userId.isEmpty) {
      throw const FormatException('Invalid user ID');
    }

    if (status is! String ||
        !['partial', 'complete', 'failed'].contains(status)) {
      throw const FormatException('Invalid analysis status');
    }

    if (timestamp != null && timestamp is! Timestamp) {
      throw const FormatException('Invalid timestamp');
    }

    final skin = _optionalMap(data['skinType']);

    return AnalysisResult(
      id: document.id,
      userId: userId,
      createdAt: (timestamp as Timestamp?)?.toDate(),
      status: status,
      skinType: skin == null
          ? null
          : SkinTypeResult.fromJson(skin),
      acne: _optionalMap(data['acne']),
      redness: _optionalMap(data['redness']),
      pigmentation: _optionalMap(data['pigmentation']),
      recommendations: _optionalMap(data['recommendations']),
    );
  }

  static Map<String, dynamic>? _optionalMap(dynamic value) {
    if (value == null) return null;

    if (value is! Map) {
      throw const FormatException('Invalid result map');
    }

    return Map<String, dynamic>.from(value);
  }
}
