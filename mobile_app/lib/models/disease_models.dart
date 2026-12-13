class AffectedRegion {
  final String label;
  final double x;
  final double y;
  final double width;
  final double height;
  final double intensity;

  const AffectedRegion({
    required this.label,
    required this.x,
    required this.y,
    required this.width,
    required this.height,
    required this.intensity,
  });

  factory AffectedRegion.fromJson(Map<String, dynamic> json) {
    return AffectedRegion(
      label: json['label'] as String? ?? 'Affected area',
      x: (json['x'] as num).toDouble(),
      y: (json['y'] as num).toDouble(),
      width: (json['width'] as num).toDouble(),
      height: (json['height'] as num).toDouble(),
      intensity: (json['intensity'] as num? ?? 0.8).toDouble(),
    );
  }
}

class ClassProbability {
  final String classLabel;
  final double probabilityPercent;
  final int rank;

  const ClassProbability({
    required this.classLabel,
    required this.probabilityPercent,
    required this.rank,
  });

  factory ClassProbability.fromJson(Map<String, dynamic> json) {
    return ClassProbability(
      classLabel: json['class_label'] as String? ?? '',
      probabilityPercent: (json['probability_percent'] as num).toDouble(),
      rank: (json['rank'] as num? ?? 1).toInt(),
    );
  }
}

class DiseaseAnalysisResult {
  final String analysisId;
  final DateTime createdAt;
  final String farmId;
  final String? treeId;
  final String? treeCode;
  final String plantPart;
  final double? latitude;
  final double? longitude;
  final String farmerObservations;
  final String predictedDisease;
  final String scientificName;
  final double confidencePercent;
  final String estimatedSeverity;
  final String confidenceNote;
  final String? uncertaintyWarning;
  final bool isUncertain;
  final bool isUnknownClass;
  final String description;
  final List<String> symptoms;
  final List<String> possibleCauses;
  final List<String> environmentalFactors;
  final List<String> preventiveActions;
  final List<AffectedRegion> affectedRegions;
  final List<ClassProbability> topPredictions;
  final bool explainabilityAvailable;
  final String modelVersion;
  final String inferenceMode;
  final bool isDemoMode;
  final String? localImagePath;

  const DiseaseAnalysisResult({
    required this.analysisId,
    required this.createdAt,
    required this.farmId,
    this.treeId,
    this.treeCode,
    required this.plantPart,
    this.latitude,
    this.longitude,
    this.farmerObservations = '',
    required this.predictedDisease,
    required this.scientificName,
    required this.confidencePercent,
    required this.estimatedSeverity,
    required this.confidenceNote,
    this.uncertaintyWarning,
    this.isUncertain = false,
    this.isUnknownClass = false,
    required this.description,
    required this.symptoms,
    required this.possibleCauses,
    required this.environmentalFactors,
    required this.preventiveActions,
    required this.affectedRegions,
    required this.topPredictions,
    required this.explainabilityAvailable,
    required this.modelVersion,
    required this.inferenceMode,
    required this.isDemoMode,
    this.localImagePath,
  });

  factory DiseaseAnalysisResult.fromJson(Map<String, dynamic> json, {String? localImagePath}) {
    return DiseaseAnalysisResult(
      analysisId: json['analysis_id'] as String,
      createdAt: DateTime.tryParse(json['created_at'] as String? ?? '') ?? DateTime.now(),
      farmId: json['farm_id'] as String? ?? 'farm-sfax-01',
      treeId: json['tree_id'] as String?,
      treeCode: json['tree_code'] as String?,
      plantPart: json['plant_part'] as String? ?? 'leaf',
      latitude: (json['latitude'] as num?)?.toDouble(),
      longitude: (json['longitude'] as num?)?.toDouble(),
      farmerObservations: json['farmer_observations'] as String? ?? '',
      predictedDisease: json['predicted_disease'] as String,
      scientificName: json['scientific_name'] as String? ?? '',
      confidencePercent: (json['confidence_percent'] as num).toDouble(),
      estimatedSeverity: json['estimated_severity'] as String? ?? 'Not estimated',
      confidenceNote: json['confidence_note'] as String? ?? '',
      uncertaintyWarning: json['uncertainty_warning'] as String?,
      isUncertain: json['is_uncertain'] as bool? ?? false,
      isUnknownClass: json['is_unknown_class'] as bool? ?? false,
      description: json['description'] as String? ?? '',
      symptoms: (json['symptoms'] as List? ?? []).cast<String>(),
      possibleCauses: (json['possible_causes'] as List? ?? []).cast<String>(),
      environmentalFactors: (json['environmental_factors'] as List? ?? []).cast<String>(),
      preventiveActions: (json['preventive_actions'] as List? ?? []).cast<String>(),
      affectedRegions: (json['affected_regions'] as List? ?? [])
          .map((e) => AffectedRegion.fromJson(e as Map<String, dynamic>))
          .toList(),
      topPredictions: (json['top_predictions'] as List? ?? [])
          .map((e) => ClassProbability.fromJson(e as Map<String, dynamic>))
          .toList(),
      explainabilityAvailable: json['explainability_available'] as bool? ?? false,
      modelVersion: json['model_version'] as String? ?? 'demo-v1',
      inferenceMode: json['inference_mode'] as String? ?? 'demo',
      isDemoMode: json['is_demo_mode'] as bool? ?? true,
      localImagePath: localImagePath,
    );
  }
}
