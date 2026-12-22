import 'acne_result.dart';

enum AcneAnalysisStatus {
  pending,
  completed,
  failed,
}

class AcneAnalysisState {
  final AcneAnalysisStatus status;
  final AcneResult? result;

  const AcneAnalysisState.pending()
      : status = AcneAnalysisStatus.pending,
        result = null;

  const AcneAnalysisState.failed()
      : status = AcneAnalysisStatus.failed,
        result = null;

  const AcneAnalysisState.completed(AcneResult value)
      : status = AcneAnalysisStatus.completed,
        result = value;

  bool get hasResult =>
      status == AcneAnalysisStatus.completed &&
      result != null;
}
