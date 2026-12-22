import 'package:flutter/material.dart';

import '../models/acne_analysis_state.dart';

/// Optional UI component.
/// Adapt colors and typography to the existing app.
class AcneResultCard extends StatelessWidget {
  final AcneAnalysisState analysis;

  const AcneResultCard({
    super.key,
    required this.analysis,
  });

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);

    if (analysis.status == AcneAnalysisStatus.pending) {
      return const Card(
        child: ListTile(
          leading: SizedBox(
            width: 24,
            height: 24,
            child: CircularProgressIndicator(
              strokeWidth: 2,
            ),
          ),
          title: Text('Acne analysis'),
          subtitle: Text('Analysis in progress'),
        ),
      );
    }

    if (analysis.status == AcneAnalysisStatus.failed ||
        analysis.result == null) {
      return const Card(
        child: ListTile(
          leading: Icon(Icons.info_outline),
          title: Text('Acne analysis'),
          subtitle: Text('Result unavailable'),
        ),
      );
    }

    final result = analysis.result!;

    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Acne analysis',
              style: theme.textTheme.titleLarge,
            ),
            const SizedBox(height: 12),
            Text(
              result.acneDetected
                  ? 'Acne detected'
                  : 'No acne detected',
              style: theme.textTheme.titleMedium,
            ),
            const SizedBox(height: 8),
            Text(
              'Estimated visible lesions: '
              '${result.acneMeasure}',
            ),
            const SizedBox(height: 12),
            Text(
              'Experimental estimate. '
              'Not a medical diagnosis.',
              style: theme.textTheme.bodySmall,
            ),
          ],
        ),
      ),
    );
  }
}
