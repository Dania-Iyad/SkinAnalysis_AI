import 'package:flutter/material.dart';

import '../lib/skin_type_result.dart';

class SkinTypeResultWidget extends StatelessWidget {
  final SkinTypeResult? result;
  final bool arabic;

  const SkinTypeResultWidget({
    super.key,
    required this.result,
    this.arabic = true,
  });

  @override
  Widget build(BuildContext context) {
    final data = result;

    if (data == null) {
      return Text(
        arabic
            ? 'نتيجة نوع البشرة غير متوفرة بعد'
            : 'Skin type result is not available yet',
      );
    }

    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              arabic ? 'نوع البشرة' : 'Skin Type',
              style: Theme.of(context).textTheme.titleMedium,
            ),
            const SizedBox(height: 8),
            Text(
              arabic ? data.arabicName : data.englishName,
              style: Theme.of(context).textTheme.headlineSmall,
            ),
            const SizedBox(height: 12),
            Text(
              arabic
                  ? 'ثقة النموذج: '
                    '${data.confidencePercent.toStringAsFixed(1)}%'
                  : 'Model confidence: '
                    '${data.confidencePercent.toStringAsFixed(1)}%',
            ),
            LinearProgressIndicator(
              value: data.confidence,
            ),
            const SizedBox(height: 12),
            Text(
              arabic
                  ? 'نتيجة تقديرية وليست تشخيصاً طبياً'
                  : 'Experimental result, not a medical diagnosis',
            ),
          ],
        ),
      ),
    );
  }
}
