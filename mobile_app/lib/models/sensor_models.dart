import 'farm_models.dart';

class SensorReading {
  final String id;
  final String stationId;
  final String stationCode;
  final String zoneName;
  final String farmId;
  final DateTime timestamp;
  final String connectionStatus;
  final double temperatureC;
  final double humidityPct;
  final double pressureHpa;
  final double soilMoisturePct;
  final double rainfallMm;
  final double leafWetnessPct;
  final double leafWetnessHours;
  final double soilTemperatureC;
  final double windSpeedKmh;
  final double? solarRadiationWm2;
  final String scenarioName;
  final bool isSimulated;
  final List<String> abnormalFlags;
  final List<String> missingSensors;

  const SensorReading({
    required this.id,
    required this.stationId,
    required this.stationCode,
    required this.zoneName,
    required this.farmId,
    required this.timestamp,
    required this.connectionStatus,
    required this.temperatureC,
    required this.humidityPct,
    required this.pressureHpa,
    required this.soilMoisturePct,
    required this.rainfallMm,
    required this.leafWetnessPct,
    required this.leafWetnessHours,
    required this.soilTemperatureC,
    required this.windSpeedKmh,
    this.solarRadiationWm2,
    required this.scenarioName,
    required this.isSimulated,
    required this.abnormalFlags,
    required this.missingSensors,
  });

  factory SensorReading.fromJson(Map<String, dynamic> json) {
    return SensorReading(
      id: json['id'] as String? ?? '',
      stationId: json['station_id'] as String? ?? '',
      stationCode: json['station_code'] as String? ?? 'ST01',
      zoneName: json['zone_name'] as String? ?? '',
      farmId: json['farm_id'] as String? ?? 'farm-sfax-01',
      timestamp: DateTime.tryParse(json['timestamp'] as String? ?? '') ?? DateTime.now(),
      connectionStatus: json['connection_status'] as String? ?? 'simulated',
      temperatureC: (json['temperature_c'] as num).toDouble(),
      humidityPct: (json['humidity_pct'] as num).toDouble(),
      pressureHpa: (json['pressure_hpa'] as num? ?? 1014.0).toDouble(),
      soilMoisturePct: (json['soil_moisture_pct'] as num).toDouble(),
      rainfallMm: (json['rainfall_mm'] as num).toDouble(),
      leafWetnessPct: (json['leaf_wetness_pct'] as num? ?? 45.0).toDouble(),
      leafWetnessHours: (json['leaf_wetness_hours'] as num).toDouble(),
      soilTemperatureC: (json['soil_temperature_c'] as num).toDouble(),
      windSpeedKmh: (json['wind_speed_kmh'] as num).toDouble(),
      solarRadiationWm2: (json['solar_radiation_wm2'] as num?)?.toDouble(),
      scenarioName: json['scenario_name'] as String? ?? 'normal',
      isSimulated: json['is_simulated'] as bool? ?? true,
      abnormalFlags: (json['abnormal_flags'] as List? ?? []).cast<String>(),
      missingSensors: (json['missing_sensors'] as List? ?? []).cast<String>(),
    );
  }
}

class SensorLatestData {
  final String farmId;
  final SensorReading latest;
  final List<SmartStationSummary> stations;
  final List<SensorReading> readingsByStation;
  final String activeScenario;
  final bool isSimulated;
  final List<String> protocolsReady;

  const SensorLatestData({
    required this.farmId,
    required this.latest,
    required this.stations,
    required this.readingsByStation,
    required this.activeScenario,
    required this.isSimulated,
    required this.protocolsReady,
  });

  factory SensorLatestData.fromJson(Map<String, dynamic> json) {
    return SensorLatestData(
      farmId: json['farm_id'] as String,
      latest: SensorReading.fromJson(json['latest'] as Map<String, dynamic>),
      stations: (json['stations'] as List? ?? [])
          .map((e) => SmartStationSummary.fromJson(e as Map<String, dynamic>))
          .toList(),
      readingsByStation: (json['readings_by_station'] as List? ?? [])
          .map((e) => SensorReading.fromJson(e as Map<String, dynamic>))
          .toList(),
      activeScenario: json['active_scenario'] as String? ?? 'normal',
      isSimulated: json['is_simulated'] as bool? ?? true,
      protocolsReady: (json['protocols_ready'] as List? ?? []).cast<String>(),
    );
  }
}

class SensorHistoryPoint {
  final String label;
  final double temperatureC;
  final double humidityPct;
  final double soilMoisturePct;
  final double rainfallMm;
  final double leafWetnessHours;
  final double windSpeedKmh;
  final double soilTemperatureC;

  const SensorHistoryPoint({
    required this.label,
    required this.temperatureC,
    required this.humidityPct,
    required this.soilMoisturePct,
    required this.rainfallMm,
    required this.leafWetnessHours,
    required this.windSpeedKmh,
    required this.soilTemperatureC,
  });

  factory SensorHistoryPoint.fromJson(Map<String, dynamic> json) {
    return SensorHistoryPoint(
      label: json['label'] as String? ?? '',
      temperatureC: (json['temperature_c'] as num).toDouble(),
      humidityPct: (json['humidity_pct'] as num).toDouble(),
      soilMoisturePct: (json['soil_moisture_pct'] as num).toDouble(),
      rainfallMm: (json['rainfall_mm'] as num).toDouble(),
      leafWetnessHours: (json['leaf_wetness_hours'] as num).toDouble(),
      windSpeedKmh: (json['wind_speed_kmh'] as num).toDouble(),
      soilTemperatureC: (json['soil_temperature_c'] as num).toDouble(),
    );
  }
}

class SensorHistorySeries {
  final String farmId;
  final String range;
  final bool isSimulated;
  final List<SensorHistoryPoint> points;
  final int missingIntervalsCount;

  const SensorHistorySeries({
    required this.farmId,
    required this.range,
    required this.isSimulated,
    required this.points,
    this.missingIntervalsCount = 0,
  });

  factory SensorHistorySeries.fromJson(Map<String, dynamic> json) {
    return SensorHistorySeries(
      farmId: json['farm_id'] as String,
      range: json['range'] as String? ?? 'daily',
      isSimulated: json['is_simulated'] as bool? ?? true,
      points: (json['points'] as List? ?? [])
          .map((e) => SensorHistoryPoint.fromJson(e as Map<String, dynamic>))
          .toList(),
      missingIntervalsCount: (json['missing_intervals_count'] as num? ?? 0).toInt(),
    );
  }
}
