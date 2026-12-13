import 'drone_models.dart';
import 'farm_models.dart';
import 'risk_models.dart';
import 'sensor_models.dart';

class AlertItem {
  final String alertId;
  final String farmId;
  final String? treeId;
  final String? stationId;
  final String title;
  final String description;
  final String category;
  final String severity;
  final double? latitude;
  final double? longitude;
  final String recommendedAction;
  final bool isRead;
  final bool isSimulated;
  final DateTime createdAt;

  const AlertItem({
    required this.alertId,
    required this.farmId,
    this.treeId,
    this.stationId,
    required this.title,
    required this.description,
    required this.category,
    required this.severity,
    this.latitude,
    this.longitude,
    required this.recommendedAction,
    required this.isRead,
    required this.isSimulated,
    required this.createdAt,
  });

  AlertItem copyWith({bool? isRead}) => AlertItem(
        alertId: alertId,
        farmId: farmId,
        treeId: treeId,
        stationId: stationId,
        title: title,
        description: description,
        category: category,
        severity: severity,
        latitude: latitude,
        longitude: longitude,
        recommendedAction: recommendedAction,
        isRead: isRead ?? this.isRead,
        isSimulated: isSimulated,
        createdAt: createdAt,
      );

  factory AlertItem.fromJson(Map<String, dynamic> json) {
    return AlertItem(
      alertId: json['alert_id'] as String,
      farmId: json['farm_id'] as String,
      treeId: json['tree_id'] as String?,
      stationId: json['station_id'] as String?,
      title: json['title'] as String,
      description: json['description'] as String? ?? '',
      category: json['category'] as String,
      severity: json['severity'] as String,
      latitude: (json['latitude'] as num?)?.toDouble(),
      longitude: (json['longitude'] as num?)?.toDouble(),
      recommendedAction: json['recommended_action'] as String? ?? '',
      isRead: json['is_read'] as bool? ?? false,
      isSimulated: json['is_simulated'] as bool? ?? true,
      createdAt: DateTime.tryParse(json['created_at'] as String? ?? '') ?? DateTime.now(),
    );
  }
}

class HistoryRecord {
  final String recordId;
  final String recordType;
  final String farmId;
  final String? treeId;
  final String? treeCode;
  final String title;
  final String subtitle;
  final String statusBadge;
  final double? confidencePercent;
  final String? estimatedSeverity;
  final String? diseaseName;
  final bool isSimulated;
  final DateTime createdAt;
  final Map<String, dynamic> details;

  const HistoryRecord({
    required this.recordId,
    required this.recordType,
    required this.farmId,
    this.treeId,
    this.treeCode,
    required this.title,
    required this.subtitle,
    required this.statusBadge,
    this.confidencePercent,
    this.estimatedSeverity,
    this.diseaseName,
    this.isSimulated = true,
    required this.createdAt,
    required this.details,
  });

  factory HistoryRecord.fromJson(Map<String, dynamic> json) {
    return HistoryRecord(
      recordId: json['record_id'] as String,
      recordType: json['record_type'] as String,
      farmId: json['farm_id'] as String,
      treeId: json['tree_id'] as String?,
      treeCode: json['tree_code'] as String?,
      title: json['title'] as String,
      subtitle: json['subtitle'] as String? ?? '',
      statusBadge: json['status_badge'] as String? ?? '',
      confidencePercent: (json['confidence_percent'] as num?)?.toDouble(),
      estimatedSeverity: json['estimated_severity'] as String?,
      diseaseName: json['disease_name'] as String?,
      isSimulated: json['is_simulated'] as bool? ?? true,
      createdAt: DateTime.tryParse(json['created_at'] as String? ?? '') ?? DateTime.now(),
      details: (json['details'] as Map<String, dynamic>? ?? {}),
    );
  }
}

class DashboardOverviewData {
  final FarmSummary farm;
  final SensorReading latestSensors;
  final RiskAssessment riskOverview;
  final List<HistoryRecord> recentActivity;
  final List<AlertItem> recentAlerts;
  final int unreadAlertsCount;
  final bool isDemoMode;
  final bool isSimulatedSensors;

  const DashboardOverviewData({
    required this.farm,
    required this.latestSensors,
    required this.riskOverview,
    required this.recentActivity,
    required this.recentAlerts,
    required this.unreadAlertsCount,
    required this.isDemoMode,
    required this.isSimulatedSensors,
  });

  factory DashboardOverviewData.fromJson(Map<String, dynamic> json) {
    return DashboardOverviewData(
      farm: FarmSummary.fromJson(json['farm'] as Map<String, dynamic>),
      latestSensors: SensorReading.fromJson(json['latest_sensors'] as Map<String, dynamic>),
      riskOverview: RiskAssessment.fromJson(json['risk_overview'] as Map<String, dynamic>),
      recentActivity: (json['recent_activity'] as List? ?? [])
          .map((e) => HistoryRecord.fromJson(e as Map<String, dynamic>))
          .toList(),
      recentAlerts: (json['recent_alerts'] as List? ?? [])
          .map((e) => AlertItem.fromJson(e as Map<String, dynamic>))
          .toList(),
      unreadAlertsCount: (json['unread_alerts_count'] as num? ?? 0).toInt(),
      isDemoMode: json['is_demo_mode'] as bool? ?? true,
      isSimulatedSensors: json['is_simulated_sensors'] as bool? ?? true,
    );
  }
}

class FarmReportData {
  final DateTime generatedAt;
  final FarmSummary farm;
  final int treesAnalyzedCount;
  final List<Map<String, dynamic>> suspectedDiseasesSummary;
  final SensorReading latestEnvironmentalConditions;
  final RiskAssessment latestRiskAssessment;
  final List<DroneMission> droneInspectionsSummary;
  final List<AlertItem> recentAlerts;
  final String dataProvenanceNote;
  final String markdownReport;

  const FarmReportData({
    required this.generatedAt,
    required this.farm,
    required this.treesAnalyzedCount,
    required this.suspectedDiseasesSummary,
    required this.latestEnvironmentalConditions,
    required this.latestRiskAssessment,
    required this.droneInspectionsSummary,
    required this.recentAlerts,
    required this.dataProvenanceNote,
    required this.markdownReport,
  });

  factory FarmReportData.fromJson(Map<String, dynamic> json) {
    return FarmReportData(
      generatedAt: DateTime.tryParse(json['generated_at'] as String? ?? '') ?? DateTime.now(),
      farm: FarmSummary.fromJson(json['farm'] as Map<String, dynamic>),
      treesAnalyzedCount: (json['trees_analyzed_count'] as num? ?? 0).toInt(),
      suspectedDiseasesSummary:
          (json['suspected_diseases_summary'] as List? ?? []).cast<Map<String, dynamic>>(),
      latestEnvironmentalConditions:
          SensorReading.fromJson(json['latest_environmental_conditions'] as Map<String, dynamic>),
      latestRiskAssessment:
          RiskAssessment.fromJson(json['latest_risk_assessment'] as Map<String, dynamic>),
      droneInspectionsSummary: (json['drone_inspections_summary'] as List? ?? [])
          .map((e) => DroneMission.fromJson(e as Map<String, dynamic>))
          .toList(),
      recentAlerts: (json['recent_alerts'] as List? ?? [])
          .map((e) => AlertItem.fromJson(e as Map<String, dynamic>))
          .toList(),
      dataProvenanceNote: json['data_provenance_note'] as String? ?? '',
      markdownReport: json['markdown_report'] as String? ?? '',
    );
  }
}
