import 'package:flutter/material.dart';

import '../lib/acne.dart';

/// Copy and adapt this example into the existing application.
/// Firebase must already be initialized and authenticated.
class AcneAnalysisView extends StatefulWidget {
  final String analysisId;

  const AcneAnalysisView({
    super.key,
    required this.analysisId,
  });

  @override
  State<AcneAnalysisView> createState() =>
      _AcneAnalysisViewState();
}

class _AcneAnalysisViewState
    extends State<AcneAnalysisView> {
  final service = AcneFirestoreService();

  late Stream<AcneAnalysisState> analysisStream;

  @override
  void initState() {
    super.initState();
    analysisStream = service.watchAnalysis(
      widget.analysisId,
    );
  }

  @override
  void didUpdateWidget(
    covariant AcneAnalysisView oldWidget,
  ) {
    super.didUpdateWidget(oldWidget);

    if (oldWidget.analysisId != widget.analysisId) {
      analysisStream = service.watchAnalysis(
        widget.analysisId,
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    return StreamBuilder<AcneAnalysisState>(
      stream: analysisStream,
      builder: (context, snapshot) {
        if (snapshot.hasError) {
          return const AcneResultCard(
            analysis: AcneAnalysisState.failed(),
          );
        }

        return AcneResultCard(
          analysis: snapshot.data ??
              const AcneAnalysisState.pending(),
        );
      },
    );
  }
}
