import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:firebase_auth/firebase_auth.dart';

import '../models/acne_result.dart';
import '../models/acne_analysis_state.dart';

/// Proposed integration adapter.
///
/// The trusted mirror/backend writes analysis results.
/// Flutter reads results for the authenticated user.
///
/// Adapt the collection path and status fields to the
/// existing approved Smart Mirror schema.
class AcneFirestoreService {
  final FirebaseFirestore firestore;
  final FirebaseAuth auth;

  AcneFirestoreService({
    FirebaseFirestore? firestore,
    FirebaseAuth? auth,
  })  : firestore = firestore ?? FirebaseFirestore.instance,
        auth = auth ?? FirebaseAuth.instance;

  String get _uid {
    final user = auth.currentUser;

    if (user == null) {
      throw StateError('Authentication required.');
    }

    return user.uid;
  }

  CollectionReference<Map<String, dynamic>>
      _analyses(String uid) {
    return firestore
        .collection('users')
        .doc(uid)
        .collection('analyses');
  }

  DocumentReference<Map<String, dynamic>>
      _analysis(String uid, String analysisId) {
    if (analysisId.trim().isEmpty ||
        analysisId.contains('/')) {
      throw ArgumentError('Invalid analysis ID.');
    }

    return _analyses(uid).doc(analysisId);
  }

  void _verifySession(String uid) {
    if (auth.currentUser?.uid != uid) {
      throw StateError('Authentication session changed.');
    }
  }

  AcneAnalysisState parseAnalysis(
    Map<String, dynamic> data,
  ) {
    final status = data['acneStatus'];
    final rawAcne = data['acne'];

    switch (status) {
      case 'pending':
        if (rawAcne != null) {
          throw const FormatException(
            'Pending Acne analysis contains a result.',
          );
        }
        return const AcneAnalysisState.pending();

      case 'failed':
        if (rawAcne != null) {
          throw const FormatException(
            'Failed Acne analysis contains a result.',
          );
        }
        return const AcneAnalysisState.failed();

      case 'completed':
        if (rawAcne is! Map) {
          throw const FormatException(
            'Completed Acne analysis has no valid result.',
          );
        }

        return AcneAnalysisState.completed(
          AcneResult.fromFirestore(
            Map<String, dynamic>.from(rawAcne),
          ),
        );

      default:
        throw const FormatException(
          'Unknown Acne analysis status.',
        );
    }
  }

  Future<AcneAnalysisState> getAnalysis(
    String analysisId,
  ) async {
    final uid = _uid;
    final snapshot = await _analysis(uid, analysisId).get();

    _verifySession(uid);

    final data = snapshot.data();

    if (!snapshot.exists || data == null) {
      throw StateError('Analysis not found.');
    }

    return parseAnalysis(data);
  }

  Stream<AcneAnalysisState> watchAnalysis(
    String analysisId,
  ) {
    final uid = _uid;

    return _analysis(uid, analysisId)
        .snapshots()
        .map((snapshot) {
      _verifySession(uid);

      final data = snapshot.data();

      if (!snapshot.exists || data == null) {
        throw StateError('Analysis not found.');
      }

      return parseAnalysis(data);
    });
  }

  Stream<QuerySnapshot<Map<String, dynamic>>>
      watchHistory({int limit = 30}) {
    if (limit < 1 || limit > 100) {
      throw ArgumentError('Invalid history limit.');
    }

    final uid = _uid;

    return _analyses(uid)
        .orderBy('createdAt', descending: true)
        .limit(limit)
        .snapshots()
        .map((snapshot) {
      _verifySession(uid);
      return snapshot;
    });
  }
}
