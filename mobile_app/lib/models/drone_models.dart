class DroneMission {
  final String id;
  final String missionCode;
  final String farmId;
  final String droneName;
  final String flightController;
  final String companionComputer;
  final String parcelName;
  final String status;
  final int batteryPct;
  final double altitudeM;
  final int imagesCollected;
  final int treesAnalyzed;
  final int suspiciousTreesCount;
  final double healthyCanopyPct;
  final double stressedCanopyPct;
  final double lastLatitude;
  final double lastLongitude;
  final DateTime startedAt;
  final DateTime? endedAt;
  final bool isSimulated;
  final String summary;

  const DroneMission({
    required this.id,
    required this.missionCode,
    required this.farmId,
    required this.droneName,
    required this.flightController,
    required this.companionComputer,
    required this.parcelName,
    required this.status,
    required this.batteryPct,
    required this.altitudeM,
    required this.imagesCollected,
    required this.treesAnalyzed,
    required this.suspiciousTreesCount,
    required this.healthyCanopyPct,
    required this.stressedCanopyPct,
    required this.lastLatitude,
    required this.lastLongitude,
    required this.startedAt,
    this.endedAt,
    this.isSimulated = true,
    required this.summary,
  });

  factory DroneMission.fromJson(Map<String, dynamic> json) {
    return DroneMission(
      id: json['id'] as String,
      missionCode: json['mission_code'] as String,
      farmId: json['farm_id'] as String,
      droneName: json['drone_name'] as String? ?? 'OliveShield UAV',
      flightController: json['flight_controller'] as String? ?? 'Pixhawk',
      companionComputer: json['companion_computer'] as String? ?? 'Raspberry Pi 5',
      parcelName: json['parcel_name'] as String? ?? '',
      status: json['status'] as String? ?? 'completed',
      batteryPct: (json['battery_pct'] as num? ?? 80).toInt(),
      altitudeM: (json['altitude_m'] as num? ?? 40).toDouble(),
      imagesCollected: (json['images_collected'] as num? ?? 0).toInt(),
      treesAnalyzed: (json['trees_analyzed'] as num? ?? 0).toInt(),
      suspiciousTreesCount: (json['suspicious_trees_count'] as num? ?? 0).toInt(),
      healthyCanopyPct: (json['healthy_canopy_pct'] as num? ?? 88).toDouble(),
      stressedCanopyPct: (json['stressed_canopy_pct'] as num? ?? 12).toDouble(),
      lastLatitude: (json['last_latitude'] as num).toDouble(),
      lastLongitude: (json['last_longitude'] as num).toDouble(),
      startedAt: DateTime.tryParse(json['started_at'] as String? ?? '') ?? DateTime.now(),
      endedAt: json['ended_at'] != null ? DateTime.tryParse(json['ended_at'] as String) : null,
      isSimulated: json['is_simulated'] as bool? ?? true,
      summary: json['summary'] as String? ?? '',
    );
  }
}

class DroneImageResult {
  final String id;
  final String missionId;
  final String filename;
  final double estimatedTreeLat;
  final double estimatedTreeLon;
  final String geolocationPrecision;
  final String detectedIssue;
  final double confidencePercent;
  final bool isSuspicious;
  final List<Map<String, dynamic>> zones;
  final List<String> recommendations;
  final bool isSimulated;

  const DroneImageResult({
    required this.id,
    required this.missionId,
    required this.filename,
    required this.estimatedTreeLat,
    required this.estimatedTreeLon,
    required this.geolocationPrecision,
    required this.detectedIssue,
    required this.confidencePercent,
    required this.isSuspicious,
    required this.zones,
    required this.recommendations,
    this.isSimulated = true,
  });

  factory DroneImageResult.fromJson(Map<String, dynamic> json) {
    return DroneImageResult(
      id: json['id'] as String,
      missionId: json['mission_id'] as String,
      filename: json['filename'] as String,
      estimatedTreeLat: (json['estimated_tree_lat'] as num).toDouble(),
      estimatedTreeLon: (json['estimated_tree_lon'] as num).toDouble(),
      geolocationPrecision: json['geolocation_precision'] as String? ?? 'Approximate',
      detectedIssue: json['detected_issue'] as String? ?? '',
      confidencePercent: (json['confidence_percent'] as num).toDouble(),
      isSuspicious: json['is_suspicious'] as bool? ?? true,
      zones: (json['zones'] as List? ?? []).cast<Map<String, dynamic>>(),
      recommendations: (json['recommendations'] as List? ?? []).cast<String>(),
      isSimulated: json['is_simulated'] as bool? ?? true,
    );
  }
}

class DroneDashboardData {
  final String farmId;
  final String droneName;
  final String connectionStatus;
  final int batteryPct;
  final DateTime? lastInspection;
  final int totalImagesCollected;
  final int totalSuspiciousTrees;
  final String missionStatus;
  final double lastLatitude;
  final double lastLongitude;
  final String architectureNote;
  final bool mavlinkReady;
  final bool isSimulated;
  final List<DroneMission> missions;
  final List<DroneImageResult> recentImages;

  const DroneDashboardData({
    required this.farmId,
    required this.droneName,
    required this.connectionStatus,
    required this.batteryPct,
    this.lastInspection,
    required this.totalImagesCollected,
    required this.totalSuspiciousTrees,
    required this.missionStatus,
    required this.lastLatitude,
    required this.lastLongitude,
    required this.architectureNote,
    required this.mavlinkReady,
    required this.isSimulated,
    required this.missions,
    required this.recentImages,
  });

  factory DroneDashboardData.fromJson(Map<String, dynamic> json) {
    return DroneDashboardData(
      farmId: json['farm_id'] as String,
      droneName: json['drone_name'] as String,
      connectionStatus: json['connection_status'] as String,
      batteryPct: (json['battery_pct'] as num? ?? 80).toInt(),
      lastInspection: json['last_inspection'] != null
          ? DateTime.tryParse(json['last_inspection'] as String)
          : null,
      totalImagesCollected: (json['total_images_collected'] as num? ?? 0).toInt(),
      totalSuspiciousTrees: (json['total_suspicious_trees'] as num? ?? 0).toInt(),
      missionStatus: json['mission_status'] as String? ?? 'standby',
      lastLatitude: (json['last_latitude'] as num).toDouble(),
      lastLongitude: (json['last_longitude'] as num).toDouble(),
      architectureNote: json['architecture_note'] as String? ?? '',
      mavlinkReady: json['mavlink_ready'] as bool? ?? true,
      isSimulated: json['is_simulated'] as bool? ?? true,
      missions: (json['missions'] as List? ?? [])
          .map((e) => DroneMission.fromJson(e as Map<String, dynamic>))
          .toList(),
      recentImages: (json['recent_images'] as List? ?? [])
          .map((e) => DroneImageResult.fromJson(e as Map<String, dynamic>))
          .toList(),
    );
  }
}
