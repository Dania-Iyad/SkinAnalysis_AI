import 'package:flutter/material.dart';

import '../lib/analysis_result.dart';
import '../lib/skin_type_repository.dart';

import 'skin_type_result_widget.dart';

class LatestAnalysisScreen extends StatefulWidget {
  const LatestAnalysisScreen({super.key});

  @override
  State<LatestAnalysisScreen> createState() =>
      _LatestAnalysisScreenState();
}

class _LatestAnalysisScreenState
    extends State<LatestAnalysisScreen> {

  late final Stream<AnalysisResult?> analysisStream;

  @override
  void initState() {
    super.initState();

    analysisStream =
        SkinTypeRepository().watchLatestAnalysis();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('نتائج تحليل البشرة'),
      ),
      body: StreamBuilder<AnalysisResult?>(
        stream: analysisStream,
        builder: (context, snapshot) {

          if (snapshot.hasError) {
            return const Center(
              child: Text('تعذر تحميل نتائج التحليل'),
            );
          }

          if (snapshot.connectionState ==
              ConnectionState.waiting) {
            return const Center(
              child: CircularProgressIndicator(),
            );
          }

          final analysis = snapshot.data;

          if (analysis == null) {
            return const Center(
              child: Text('لا توجد تحليلات بعد'),
            );
          }

          return ListView(
            padding: const EdgeInsets.all(16),
            children: [
              SkinTypeResultWidget(
                result: analysis.skinType,
              ),
            ],
          );
        },
      ),
    );
  }
}
