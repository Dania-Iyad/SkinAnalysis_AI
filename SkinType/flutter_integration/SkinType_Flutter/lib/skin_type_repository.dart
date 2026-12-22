import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:firebase_auth/firebase_auth.dart';

import 'analysis_result.dart';

class SkinTypeRepository {
  final FirebaseFirestore firestore;
  final FirebaseAuth auth;

  SkinTypeRepository({
    FirebaseFirestore? firestore,
    FirebaseAuth? auth,
  }) : firestore = firestore ?? FirebaseFirestore.instance,
       auth = auth ?? FirebaseAuth.instance;

  CollectionReference<Map<String, dynamic>>
      _analyses() {
    final user = auth.currentUser;

    if (user == null) {
      throw StateError('User is not authenticated');
    }

    return firestore
        .collection('users')
        .doc(user.uid)
        .collection('analyses');
  }

  Stream<List<AnalysisResult>> watchHistory({
    int limit = 50,
  }) {
    return _analyses()
        .orderBy('createdAt', descending: true)
        .limit(limit)
        .snapshots()
        .map(
          (snapshot) => snapshot.docs
              .map(AnalysisResult.fromFirestore)
              .toList(),
        );
  }

  Stream<AnalysisResult?> watchLatestAnalysis() {
    return watchHistory(limit: 1).map(
      (results) => results.isEmpty ? null : results.first,
    );
  }

  Stream<AnalysisResult?> watchAnalysis(String id) {
    return _analyses()
        .doc(id)
        .snapshots()
        .map(
          (document) => document.exists
              ? AnalysisResult.fromFirestore(document)
              : null,
        );
  }
}
