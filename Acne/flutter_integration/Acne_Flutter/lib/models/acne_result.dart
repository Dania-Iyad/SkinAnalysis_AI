import 'dart:convert';

/// Experimental model prediction, not a medical diagnosis.
class AcneBoundingBox {
  final double x1;
  final double y1;
  final double x2;
  final double y2;

  AcneBoundingBox({
    required this.x1,
    required this.y1,
    required this.x2,
    required this.y2,
  }) {
    final coordinates = [x1, y1, x2, y2];

    if (coordinates.any((v) => !v.isFinite || v < 0)) {
      throw const FormatException(
        'Invalid acne box coordinates.',
      );
    }

    if (x2 <= x1 || y2 <= y1) {
      throw const FormatException(
        'Invalid acne box dimensions.',
      );
    }
  }

  factory AcneBoundingBox.fromJson(dynamic value) {
    if (value is! List || value.length != 4) {
      throw const FormatException(
        'An acne bounding box must contain four numbers.',
      );
    }

    if (value.any((v) => v is! num)) {
      throw const FormatException(
        'Bounding box coordinates must be numeric.',
      );
    }

    return AcneBoundingBox(
      x1: (value[0] as num).toDouble(),
      y1: (value[1] as num).toDouble(),
      x2: (value[2] as num).toDouble(),
      y2: (value[3] as num).toDouble(),
    );
  }

  List<double> toJson() => [x1, y1, x2, y2];

  Map<String, double> toFirestore() => {
        'x1': x1,
        'y1': y1,
        'x2': x2,
        'y2': y2,
      };

  factory AcneBoundingBox.fromFirestore(dynamic value) {
    if (value is! Map ||
        value.length != 4 ||
        !value.containsKey('x1') ||
        !value.containsKey('y1') ||
        !value.containsKey('x2') ||
        !value.containsKey('y2')) {
      throw const FormatException(
        'Invalid Firestore acne bounding box.',
      );
    }

    return AcneBoundingBox.fromJson([
      value['x1'],
      value['y1'],
      value['x2'],
      value['y2'],
    ]);
  }
}


class AcneResult {
  final bool acneDetected;
  final int acneMeasure;
  final List<AcneBoundingBox> acneLocations;

  AcneResult({
    required this.acneDetected,
    required this.acneMeasure,
    required List<AcneBoundingBox> acneLocations,
  }) : acneLocations = List.unmodifiable(acneLocations) {
    if (acneMeasure < 0) {
      throw const FormatException(
        'Acne count cannot be negative.',
      );
    }

    if (acneMeasure != this.acneLocations.length) {
      throw const FormatException(
        'Acne count and locations are inconsistent.',
      );
    }

    if (acneDetected != (acneMeasure > 0)) {
      throw const FormatException(
        'Acne presence and count are inconsistent.',
      );
    }
  }

  factory AcneResult.fromJson(Map<String, dynamic> json) {
    const requiredKeys = {
      'acne_detected',
      'acne_measure',
      'acne_locations',
    };

    if (json.length != requiredKeys.length ||
        !requiredKeys.every(json.containsKey)) {
      throw const FormatException(
        'Invalid Acne result fields.',
      );
    }

    final detected = json['acne_detected'];
    final count = json['acne_measure'];
    final locations = json['acne_locations'];

    if (detected is! bool ||
        count is! int ||
        locations is! List) {
      throw const FormatException(
        'Invalid Acne result field types.',
      );
    }

    return AcneResult(
      acneDetected: detected,
      acneMeasure: count,
      acneLocations: locations
          .map(AcneBoundingBox.fromJson)
          .toList(),
    );
  }

  factory AcneResult.fromJsonString(String source) {
    final decoded = jsonDecode(source);

    if (decoded is! Map<String, dynamic>) {
      throw const FormatException(
        'Expected an Acne JSON object.',
      );
    }

    return AcneResult.fromJson(decoded);
  }

  Map<String, dynamic> toJson() => {
        'acne_detected': acneDetected,
        'acne_measure': acneMeasure,
        'acne_locations': acneLocations
            .map((box) => box.toJson())
            .toList(),
      };

  String toJsonString() => jsonEncode(toJson());

  /// Firestore does not support arrays directly inside arrays.
  /// Store each bounding box as a map instead.
  Map<String, dynamic> toFirestore() => {
        'acne_detected': acneDetected,
        'acne_measure': acneMeasure,
        'acne_locations': acneLocations
            .map((box) => box.toFirestore())
            .toList(),
      };

  factory AcneResult.fromFirestore(
    Map<String, dynamic> data,
  ) {
    final locations = data['acne_locations'];

    if (locations is! List) {
      throw const FormatException(
        'Invalid Firestore acne locations.',
      );
    }

    return AcneResult.fromJson({
      ...data,
      'acne_locations': locations
          .map(AcneBoundingBox.fromFirestore)
          .map((box) => box.toJson())
          .toList(),
    });
  }
}
