class SmartStationSummary {
  final String stationId;
  final String stationCode;
  final String name;
  final String zoneName;
  final double latitude;
  final double longitude;
  final String hardwareType;
  final String connectionStatus;
  final int batteryPct;
  final double latestSoilMoisturePct;

  const SmartStationSummary({
    required this.stationId,
    required this.stationCode,
    required this.name,
    required this.zoneName,
    required this.latitude,
    required this.longitude,
    required this.hardwareType,
    required this.connectionStatus,
    required this.batteryPct,
    required this.latestSoilMoisturePct,
  });

  factory SmartStationSummary.fromJson(Map<String, dynamic> json) {
    return SmartStationSummary(
      stationId: json['station_id'] as String? ?? '',
      stationCode: json['station_code'] as String? ?? 'ST01',
      name: json['name'] as String? ?? '',
      zoneName: json['zone_name'] as String? ?? '',
      latitude: (json['latitude'] as num).toDouble(),
      longitude: (json['longitude'] as num).toDouble(),
      hardwareType: json['hardware_type'] as String? ?? 'ESP32',
      connectionStatus: json['connection_status'] as String? ?? 'simulated',
      batteryPct: (json['battery_pct'] as num? ?? 90).toInt(),
      latestSoilMoisturePct: (json['latest_soil_moisture_pct'] as num? ?? 30).toDouble(),
    );
  }
}

class OliveTreeSummary {
  final String id;
  final String treeCode;
  final String farmId;
  final double latitude;
  final double longitude;
  final String cultivar;
  final int? plantingYear;
  final String healthStatus;
  final DateTime? lastInspectionAt;
  final String latestDiagnosis;
  final String notes;
  final bool isSimulated;

  const OliveTreeSummary({
    required this.id,
    required this.treeCode,
    required this.farmId,
    required this.latitude,
    required this.longitude,
    required this.cultivar,
    this.plantingYear,
    required this.healthStatus,
    this.lastInspectionAt,
    required this.latestDiagnosis,
    required this.notes,
    this.isSimulated = true,
  });

  factory OliveTreeSummary.fromJson(Map<String, dynamic> json) {
    return OliveTreeSummary(
      id: json['id'] as String,
      treeCode: json['tree_code'] as String,
      farmId: json['farm_id'] as String,
      latitude: (json['latitude'] as num).toDouble(),
      longitude: (json['longitude'] as num).toDouble(),
      cultivar: json['cultivar'] as String? ?? 'Chemlali',
      plantingYear: (json['planting_year'] as num?)?.toInt(),
      healthStatus: json['health_status'] as String? ?? 'Healthy',
      lastInspectionAt: json['last_inspection_at'] != null
          ? DateTime.tryParse(json['last_inspection_at'] as String)
          : null,
      latestDiagnosis: json['latest_diagnosis'] as String? ?? 'Healthy',
      notes: json['notes'] as String? ?? '',
      isSimulated: json['is_simulated'] as bool? ?? true,
    );
  }
}

class OliveTreeDetail {
  final OliveTreeSummary tree;
  final String farmName;
  final List<Map<String, dynamic>> analyses;
  final Map<String, dynamic> environmentalContext;
  final List<Map<String, dynamic>> monitoringHistory;

  const OliveTreeDetail({
    required this.tree,
    required this.farmName,
    required this.analyses,
    required this.environmentalContext,
    required this.monitoringHistory,
  });

  factory OliveTreeDetail.fromJson(Map<String, dynamic> json) {
    return OliveTreeDetail(
      tree: OliveTreeSummary.fromJson(json['tree'] as Map<String, dynamic>),
      farmName: json['farm_name'] as String? ?? '',
      analyses: (json['analyses'] as List? ?? []).cast<Map<String, dynamic>>(),
      environmentalContext: (json['environmental_context'] as Map<String, dynamic>? ?? {}),
      monitoringHistory: (json['monitoring_history'] as List? ?? []).cast<Map<String, dynamic>>(),
    );
  }
}

class FarmSummary {
  final String farmId;
  final String name;
  final String region;
  final double latitude;
  final double longitude;
  final double areaHectares;
  final int totalTrees;
  final int healthyTreesCount;
  final int inspectionTreesCount;
  final int suspectedDiseaseTreesCount;
  final String cultivar;
  final String healthStatus;
  final int healthScore;
  final List<List<double>> boundaryPolygon;
  final List<SmartStationSummary> stations;
  final bool isSimulated;

  const FarmSummary({
    required this.farmId,
    required this.name,
    required this.region,
    required this.latitude,
    required this.longitude,
    required this.areaHectares,
    required this.totalTrees,
    required this.healthyTreesCount,
    required this.inspectionTreesCount,
    required this.suspectedDiseaseTreesCount,
    required this.cultivar,
    required this.healthStatus,
    required this.healthScore,
    required this.boundaryPolygon,
    required this.stations,
    this.isSimulated = true,
  });

  factory FarmSummary.fromJson(Map<String, dynamic> json) {
    final poly = (json['boundary_polygon'] as List? ?? [])
        .map((pt) => (pt as List).map((v) => (v as num).toDouble()).toList())
        .toList();
    return FarmSummary(
      farmId: json['farm_id'] as String,
      name: json['name'] as String,
      region: json['region'] as String,
      latitude: (json['latitude'] as num).toDouble(),
      longitude: (json['longitude'] as num).toDouble(),
      areaHectares: (json['area_hectares'] as num).toDouble(),
      totalTrees: (json['total_trees'] as num).toInt(),
      healthyTreesCount: (json['healthy_trees_count'] as num? ?? 0).toInt(),
      inspectionTreesCount: (json['inspection_trees_count'] as num? ?? 0).toInt(),
      suspectedDiseaseTreesCount: (json['suspected_disease_trees_count'] as num? ?? 0).toInt(),
      cultivar: json['cultivar'] as String? ?? 'Chemlali',
      healthStatus: json['health_status'] as String? ?? 'Good',
      healthScore: (json['health_score'] as num? ?? 85).toInt(),
      boundaryPolygon: poly,
      stations: (json['stations'] as List? ?? [])
          .map((s) => SmartStationSummary.fromJson(s as Map<String, dynamic>))
          .toList(),
      isSimulated: json['is_simulated'] as bool? ?? true,
    );
  }
}

class FarmMapData {
  final FarmSummary farm;
  final List<OliveTreeSummary> trees;
  final List<SmartStationSummary> stations;
  final List<Map<String, dynamic>> droneZones;
  final List<Map<String, dynamic>> recentDetections;
  final bool isSimulated;

  const FarmMapData({
    required this.farm,
    required this.trees,
    required this.stations,
    required this.droneZones,
    required this.recentDetections,
    this.isSimulated = true,
  });

  factory FarmMapData.fromJson(Map<String, dynamic> json) {
    return FarmMapData(
      farm: FarmSummary.fromJson(json['farm'] as Map<String, dynamic>),
      trees: (json['trees'] as List? ?? [])
          .map((e) => OliveTreeSummary.fromJson(e as Map<String, dynamic>))
          .toList(),
      stations: (json['stations'] as List? ?? [])
          .map((e) => SmartStationSummary.fromJson(e as Map<String, dynamic>))
          .toList(),
      droneZones: (json['drone_zones'] as List? ?? []).cast<Map<String, dynamic>>(),
      recentDetections: (json['recent_detections'] as List? ?? []).cast<Map<String, dynamic>>(),
      isSimulated: json['is_simulated'] as bool? ?? true,
    );
  }
}
