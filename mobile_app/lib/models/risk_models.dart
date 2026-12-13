class RiskFactor {
  final String factorName;
  final String currentValue;
  final double contributionScore;
  final String impactLevel;
  final String explanation;

  const RiskFactor({
    required this.factorName,
    required this.currentValue,
    required this.contributionScore,
    required this.impactLevel,
    required this.explanation,
  });

  factory RiskFactor.fromJson(Map<String, dynamic> json) {
    return RiskFactor(
      factorName: json['factor_name'] as String,
      currentValue: json['current_value'] as String,
      contributionScore: (json['contribution_score'] as num).toDouble(),
      impactLevel: json['impact_level'] as String,
      explanation: json['explanation'] as String,
    );
  }
}

class RiskForecastPoint {
  final String dayLabel;
  final double riskScore;
  final String riskLevel;
  final double expectedHumidityPct;
  final double expectedTempC;

  const RiskForecastPoint({
    required this.dayLabel,
    required this.riskScore,
    required this.riskLevel,
    required this.expectedHumidityPct,
    required this.expectedTempC,
  });

  factory RiskForecastPoint.fromJson(Map<String, dynamic> json) {
    return RiskForecastPoint(
      dayLabel: json['day_label'] as String,
      riskScore: (json['risk_score'] as num).toDouble(),
      riskLevel: json['risk_level'] as String,
      expectedHumidityPct: (json['expected_humidity_pct'] as num).toDouble(),
      expectedTempC: (json['expected_temp_c'] as num).toDouble(),
    );
  }
}

class RiskAssessment {
  final String assessmentId;
  final DateTime createdAt;
  final String farmId;
  final double riskScore;
  final String riskLevel;
  final List<String> diseaseCategoriesAtRisk;
  final List<RiskFactor> contributingFactors;
  final List<RiskForecastPoint> shortTermForecast;
  final List<String> recommendedMonitoringActions;
  final String scientificDisclaimer;
  final String modelMode;
  final bool isDemoMode;

  const RiskAssessment({
    required this.assessmentId,
    required this.createdAt,
    required this.farmId,
    required this.riskScore,
    required this.riskLevel,
    required this.diseaseCategoriesAtRisk,
    required this.contributingFactors,
    required this.shortTermForecast,
    required this.recommendedMonitoringActions,
    required this.scientificDisclaimer,
    required this.modelMode,
    required this.isDemoMode,
  });

  factory RiskAssessment.fromJson(Map<String, dynamic> json) {
    return RiskAssessment(
      assessmentId: json['assessment_id'] as String,
      createdAt: DateTime.tryParse(json['created_at'] as String? ?? '') ?? DateTime.now(),
      farmId: json['farm_id'] as String,
      riskScore: (json['risk_score'] as num).toDouble(),
      riskLevel: json['risk_level'] as String,
      diseaseCategoriesAtRisk: (json['disease_categories_at_risk'] as List? ?? []).cast<String>(),
      contributingFactors: (json['contributing_factors'] as List? ?? [])
          .map((e) => RiskFactor.fromJson(e as Map<String, dynamic>))
          .toList(),
      shortTermForecast: (json['short_term_forecast'] as List? ?? [])
          .map((e) => RiskForecastPoint.fromJson(e as Map<String, dynamic>))
          .toList(),
      recommendedMonitoringActions: (json['recommended_monitoring_actions'] as List? ?? []).cast<String>(),
      scientificDisclaimer: json['scientific_disclaimer'] as String? ?? '',
      modelMode: json['model_mode'] as String? ?? 'rule_based_baseline',
      isDemoMode: json['is_demo_mode'] as bool? ?? true,
    );
  }
}
