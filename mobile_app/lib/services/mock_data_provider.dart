import '../models/alert_history_models.dart';
import '../models/auth_models.dart';
import '../models/disease_models.dart';
import '../models/drone_models.dart';
import '../models/farm_models.dart';
import '../models/risk_models.dart';
import '../models/sensor_models.dart';

/// Realistic simulated Demo Mode fallback when backend is offline or unreachable.
class MockDataProvider {
  static UserProfile demoUser() => const UserProfile(
        id: 'user-demo-01',
        fullName: 'Karim Ben Salah',
        email: 'karim.oliveshield@demo.local',
        preferredLanguage: 'fr',
        farmName: 'Domaine El Zeitoun – Parcelle Nord',
        farmLocation: 'Sfax, Tunisia',
        isDemoUser: true,
      );

  static List<FarmSummary> farms() => [
        const FarmSummary(
          farmId: 'farm-sfax-01',
          name: 'Domaine El Zeitoun – Parcelle Nord',
          region: 'Sfax Coastal Belt, Tunisia',
          latitude: 34.8124,
          longitude: 10.7186,
          areaHectares: 42.5,
          totalTrees: 1850,
          healthyTreesCount: 2,
          inspectionTreesCount: 2,
          suspectedDiseaseTreesCount: 2,
          cultivar: 'Chemlali & Koroneiki',
          healthStatus: 'Moderate Attention',
          healthScore: 84,
          boundaryPolygon: [
            [34.8152, 10.7150],
            [34.8154, 10.7222],
            [34.8090, 10.7220],
            [34.8092, 10.7148],
          ],
          stations: [
            SmartStationSummary(
              stationId: 'station-st01',
              stationCode: 'ST01',
              name: 'North-A Weather & Soil Station',
              zoneName: 'Parcel North-A',
              latitude: 34.8141,
              longitude: 10.7172,
              hardwareType: 'ESP32 + BME280 + Soil/Leaf/Rain/Wind',
              connectionStatus: 'simulated',
              batteryPct: 96,
              latestSoilMoisturePct: 29.4,
            ),
            SmartStationSummary(
              stationId: 'station-st03',
              stationCode: 'ST03',
              name: 'South Terrace Drip Node',
              zoneName: 'South Terrace',
              latitude: 34.8096,
              longitude: 10.7165,
              hardwareType: 'ESP32 + Soil Moisture',
              connectionStatus: 'simulated',
              batteryPct: 84,
              latestSoilMoisturePct: 19.2,
            ),
          ],
        ),
        const FarmSummary(
          farmId: 'farm-meknes-02',
          name: 'Atlas Olive Terraces',
          region: 'Meknes Foothills, Morocco',
          latitude: 33.8935,
          longitude: -5.5473,
          areaHectares: 28.0,
          totalTrees: 1240,
          healthyTreesCount: 1,
          inspectionTreesCount: 1,
          suspectedDiseaseTreesCount: 0,
          cultivar: 'Picholine Marocaine',
          healthStatus: 'Good',
          healthScore: 92,
          boundaryPolygon: [
            [33.8960, -5.5505],
            [33.8961, -5.5442],
            [33.8910, -5.5445],
            [33.8912, -5.5508],
          ],
          stations: [],
        ),
      ];

  static List<OliveTreeSummary> trees(String farmId) {
    final now = DateTime.now();
    return [
      OliveTreeSummary(
        id: 'tree-ol-001',
        treeCode: 'OL-001',
        farmId: farmId,
        latitude: 34.8138,
        longitude: 10.7176,
        cultivar: 'Chemlali',
        plantingYear: 2008,
        healthStatus: 'Suspected Disease',
        lastInspectionAt: now.subtract(const Duration(hours: 5)),
        latestDiagnosis: 'Peacock Spot - Possible (Demo)',
        notes: 'Circular dark spots with yellow halos observed on lower shaded shoots.',
      ),
      OliveTreeSummary(
        id: 'tree-ol-002',
        treeCode: 'OL-002',
        farmId: farmId,
        latitude: 34.8132,
        longitude: 10.7192,
        cultivar: 'Chemlali',
        plantingYear: 2008,
        healthStatus: 'Needs Inspection',
        lastInspectionAt: now.subtract(const Duration(days: 1)),
        latestDiagnosis: 'Drone vigor anomaly flagged',
        notes: 'Adjacent to OL-001; inspect lower canopy.',
      ),
      OliveTreeSummary(
        id: 'tree-ol-003',
        treeCode: 'OL-003',
        farmId: farmId,
        latitude: 34.8120,
        longitude: 10.7201,
        cultivar: 'Koroneiki',
        plantingYear: 2014,
        healthStatus: 'Healthy',
        lastInspectionAt: now.subtract(const Duration(days: 3)),
        latestDiagnosis: 'Healthy Leaf',
        notes: 'Good canopy aeration.',
      ),
      OliveTreeSummary(
        id: 'tree-ol-004',
        treeCode: 'OL-004',
        farmId: farmId,
        latitude: 34.8104,
        longitude: 10.7168,
        cultivar: 'Chemlali',
        plantingYear: 2010,
        healthStatus: 'Needs Inspection',
        lastInspectionAt: now.subtract(const Duration(days: 2)),
        latestDiagnosis: 'Water stress watch',
        notes: 'Near ST03 low soil moisture sensor.',
      ),
      OliveTreeSummary(
        id: 'tree-ol-005',
        treeCode: 'OL-005',
        farmId: farmId,
        latitude: 34.8114,
        longitude: 10.7183,
        cultivar: 'Koroneiki',
        plantingYear: 2016,
        healthStatus: 'Healthy',
        lastInspectionAt: now.subtract(const Duration(days: 4)),
        latestDiagnosis: 'Healthy Leaf',
        notes: 'Healthy vigorous shoots.',
      ),
    ];
  }

  static SensorLatestData sensors(String farmId, {String scenario = 'high_humidity'}) {
    final now = DateTime.now();
    final map = <String, Map<String, double>>{
      'normal': {'t': 21.5, 'h': 61.0, 'p': 1015.4, 'sm': 31.5, 'r': 0.0, 'lw': 22.0, 'lwh': 2.5, 'st': 18.8, 'w': 9.2},
      'high_humidity': {'t': 18.2, 'h': 87.5, 'p': 1011.8, 'sm': 34.0, 'r': 1.4, 'lw': 78.0, 'lwh': 10.5, 'st': 16.4, 'w': 4.2},
      'rainy': {'t': 16.4, 'h': 91.0, 'p': 1006.5, 'sm': 44.5, 'r': 14.8, 'lw': 92.0, 'lwh': 13.0, 'st': 15.1, 'w': 15.8},
      'low_soil_moisture': {'t': 31.2, 'h': 36.0, 'p': 1016.2, 'sm': 15.8, 'r': 0.0, 'lw': 6.0, 'lwh': 0.5, 'st': 26.4, 'w': 13.5},
      'high_temperature': {'t': 39.4, 'h': 26.0, 'p': 1013.1, 'sm': 19.5, 'r': 0.0, 'lw': 2.0, 'lwh': 0.0, 'st': 30.2, 'w': 18.4},
      'long_leaf_wetness': {'t': 15.8, 'h': 89.0, 'p': 1012.0, 'sm': 35.0, 'r': 2.2, 'lw': 88.0, 'lwh': 14.5, 'st': 14.9, 'w': 2.8},
    };
    final p = map[scenario] ?? map['high_humidity']!;
    final latest = SensorReading(
      id: 'meas-offline-1',
      stationId: 'station-st01',
      stationCode: 'ST01',
      zoneName: 'Parcel North-A',
      farmId: farmId,
      timestamp: now,
      connectionStatus: 'simulated',
      temperatureC: p['t']!,
      humidityPct: p['h']!,
      pressureHpa: p['p']!,
      soilMoisturePct: p['sm']!,
      rainfallMm: p['r']!,
      leafWetnessPct: p['lw']!,
      leafWetnessHours: p['lwh']!,
      soilTemperatureC: p['st']!,
      windSpeedKmh: p['w']!,
      solarRadiationWm2: null,
      scenarioName: scenario,
      isSimulated: true,
      abnormalFlags: [
        if (p['h']! >= 82) 'High Relative Humidity (>=82%)',
        if (p['sm']! < 20) 'Low Soil Moisture (<20%)',
        if (p['lwh']! >= 9) 'Prolonged Leaf Wetness (>=9h)',
      ],
      missingSensors: const ['Solar Radiation (Optional)'],
    );
    return SensorLatestData(
      farmId: farmId,
      latest: latest,
      stations: farms().first.stations,
      readingsByStation: [latest],
      activeScenario: scenario,
      isSimulated: true,
      protocolsReady: const ['HTTP POST /api/sensors/measurements', 'MQTT', 'LoRaWAN Ready'],
    );
  }

  static SensorHistorySeries sensorHistory(String farmId, String range) {
    final labels = range == 'weekly'
        ? ['D-6', 'D-5', 'D-4', 'D-3', 'D-2', 'D-1', 'Today']
        : ['00h', '04h', '08h', '12h', '16h', '20h', '24h'];
    final temps = [15.0, 14.2, 16.5, 22.8, 24.1, 19.6, 18.2];
    final hums = [84.0, 88.0, 79.0, 62.0, 58.0, 76.0, 87.5];
    final soils = [30.1, 30.8, 31.2, 30.6, 29.8, 32.0, 34.0];
    final rains = [0.6, 1.4, 0.0, 0.0, 0.0, 0.4, 1.4];
    final wets = [7.5, 9.2, 6.0, 1.5, 0.5, 4.5, 10.5];
    return SensorHistorySeries(
      farmId: farmId,
      range: range,
      isSimulated: true,
      points: List.generate(
        labels.length,
        (i) => SensorHistoryPoint(
          label: labels[i],
          temperatureC: temps[i],
          humidityPct: hums[i],
          soilMoisturePct: soils[i],
          rainfallMm: rains[i],
          leafWetnessHours: wets[i],
          windSpeedKmh: 8.5 + i * 0.7,
          soilTemperatureC: temps[i] - 2.0,
        ),
      ),
    );
  }

  static RiskAssessment riskAssessment(String farmId) {
    return RiskAssessment(
      assessmentId: 'risk-offline-01',
      createdAt: DateTime.now(),
      farmId: farmId,
      riskScore: 76.0,
      riskLevel: 'High',
      diseaseCategoriesAtRisk: const ['Peacock Spot (Venturia oleagina)', 'Cercosporiosis'],
      contributingFactors: const [
        RiskFactor(
          factorName: 'Relative Humidity',
          currentValue: '87.5%',
          contributionScore: 94.0,
          impactLevel: 'High',
          explanation: 'High relative humidity (>=80%) supports fungal spore germination.',
        ),
        RiskFactor(
          factorName: 'Leaf Wetness Duration',
          currentValue: '10.5 h',
          contributionScore: 90.0,
          impactLevel: 'High',
          explanation: 'Prolonged leaf wetness (>=8h) favors foliar infection windows.',
        ),
        RiskFactor(
          factorName: 'Air Temperature',
          currentValue: '18.2 °C',
          contributionScore: 94.0,
          impactLevel: 'High',
          explanation: 'Mild temperature (12–22°C) matches optimal germination window.',
        ),
      ],
      shortTermForecast: const [
        RiskForecastPoint(dayLabel: 'Today', riskScore: 76, riskLevel: 'High', expectedHumidityPct: 87, expectedTempC: 18.2),
        RiskForecastPoint(dayLabel: '+24h', riskScore: 79, riskLevel: 'High', expectedHumidityPct: 88, expectedTempC: 17.9),
        RiskForecastPoint(dayLabel: '+48h', riskScore: 72, riskLevel: 'High', expectedHumidityPct: 80, expectedTempC: 19.0),
        RiskForecastPoint(dayLabel: '+72h', riskScore: 61, riskLevel: 'High', expectedHumidityPct: 72, expectedTempC: 20.4),
        RiskForecastPoint(dayLabel: '+96h', riskScore: 49, riskLevel: 'Moderate', expectedHumidityPct: 65, expectedTempC: 21.6),
      ],
      recommendedMonitoringActions: const [
        'Inspect lower shaded foliage in Parcel North-A within 48 hours.',
        'Avoid evening irrigation that prolongs leaf wetness.',
        'Consult a certified agronomist before any authorized preventive intervention.',
      ],
      scientificDisclaimer:
          'Environmental Suitability Estimate Only: Weather favorability does NOT prove that a pathogen is present.',
      modelMode: 'rule_based_baseline',
      isDemoMode: true,
    );
  }

  static DiseaseAnalysisResult demoDiseaseResult(
    String sampleKey,
    String farmId,
    String plantPart, {
    String? treeId,
    String? localPath,
  }) {
    final presets = <String, Map<String, dynamic>>{
      'peacock_spot': {
        'name': 'Peacock Spot',
        'sci': 'Venturia oleagina',
        'conf': 87.4,
        'desc': 'Fungal foliar disease causing circular dark lesions with yellow halos on upper olive leaves.',
        'sym': ['Circular dark spots on upper leaf', 'Yellow halo around mature lesions', 'Lower-branch leaf drop'],
        'causes': ['Venturia oleagina fungal conidia', 'Rain splash in dense canopies'],
        'env': ['Mild 10–20°C temperature', 'Relative humidity >= 80%', 'Prolonged leaf wetness'],
        'actions': ['Prune canopy interiors in dry weather', 'Avoid excess nitrogen', 'Consult a local agronomist'],
        'regions': [
          {'label': 'Peacock lesion + halo', 'x': 0.24, 'y': 0.30, 'width': 0.22, 'height': 0.20, 'intensity': 0.86},
        ],
      },
      'anthracnose': {
        'name': 'Anthracnose',
        'sci': 'Colletotrichum spp.',
        'conf': 84.9,
        'desc': 'Fungal fruit and twig rot causing sunken necrotic lesions and mummified olives.',
        'sym': ['Sunken dark brown lesions on fruits', 'Orange-pink spore masses in wet weather'],
        'causes': ['Colletotrichum spp. infection during ripening'],
        'env': ['Temperatures 18–26°C with rainfall', 'High humidity > 85%'],
        'actions': ['Prioritize early harvest in humid parcels', 'Remove mummified fruits post-harvest'],
        'regions': [
          {'label': 'Sunken fruit lesion', 'x': 0.32, 'y': 0.28, 'width': 0.28, 'height': 0.31, 'intensity': 0.91},
        ],
      },
      'cercosporiosis': {
        'name': 'Cercosporiosis',
        'sci': 'Pseudocercospora cladosporioides',
        'conf': 81.2,
        'desc': 'Fungal leaf mold causing upper yellowing and gray sooty sporulation on leaf undersides.',
        'sym': ['Diffuse upper chlorosis', 'Grayish sooty lower leaf coating'],
        'causes': ['Pseudocercospora cladosporioides'],
        'env': ['Prolonged high humidity and dense canopies'],
        'actions': ['Improve canopy ventilation by pruning', 'Avoid evening irrigation'],
        'regions': [
          {'label': 'Grayish spore zone', 'x': 0.45, 'y': 0.40, 'width': 0.28, 'height': 0.25, 'intensity': 0.80},
        ],
      },
      'olive_knot': {
        'name': 'Olive Knot',
        'sci': 'Pseudomonas savastanoi pv. oleae',
        'conf': 89.1,
        'desc': 'Bacterial disease producing rough woody galls on twigs and branches following bark wounds.',
        'sym': ['Rough woody galls on twigs/branches', 'Localized dieback'],
        'causes': ['Bacterial entry via pruning, frost, or hail wounds'],
        'env': ['Rain splash coinciding with fresh wounds'],
        'actions': ['Prune ONLY in dry weather', 'Disinfect tools between trees'],
        'regions': [
          {'label': 'Woody bacterial gall', 'x': 0.36, 'y': 0.32, 'width': 0.26, 'height': 0.28, 'intensity': 0.94},
        ],
      },
      'healthy_leaf': {
        'name': 'Healthy Leaf',
        'sci': 'Olea europaea',
        'conf': 93.8,
        'desc': 'No characteristic lesions detected; leaf appearance is consistent with healthy foliage.',
        'sym': ['Uniform olive-green leaf blade', 'Intact margins'],
        'causes': ['Healthy status'],
        'env': ['Continue monitoring sensor trends'],
        'actions': ['Maintain weekly scouting and balanced drip irrigation'],
        'regions': <Map<String, dynamic>>[],
      },
      'other_unknown': {
        'name': 'Other / Unknown',
        'sci': 'Unclassified or Uncertain Sample',
        'conf': 48.5,
        'desc': 'Image falls outside supported classes or lacks clarity for reliable recognition.',
        'sym': ['Unclear visual pattern'],
        'causes': ['Image blur, poor lighting, or unsupported symptom'],
        'env': ['Check sensors for abiotic stress'],
        'actions': ['Retake a sharp close-up photo in good lighting', 'Consult an agronomist if symptoms persist'],
        'regions': <Map<String, dynamic>>[],
      },
    };
    final p = presets[sampleKey] ?? presets['peacock_spot']!;
    final isUnknown = sampleKey == 'other_unknown';
    return DiseaseAnalysisResult(
      analysisId: 'scan-offline-${DateTime.now().millisecondsSinceEpoch}',
      createdAt: DateTime.now(),
      farmId: farmId,
      treeId: treeId,
      plantPart: plantPart,
      predictedDisease: p['name'] as String,
      scientificName: p['sci'] as String,
      confidencePercent: p['conf'] as double,
      estimatedSeverity: 'Not estimated',
      confidenceNote:
          '[DEMO MODE] Confidence measures classification certainty only — NOT % of tree affected. Severity is Not estimated.',
      uncertaintyWarning: isUnknown
          ? 'Unknown or unsupported image: retake a clear close-up photo or consult a specialist.'
          : null,
      isUncertain: isUnknown,
      isUnknownClass: isUnknown,
      description: p['desc'] as String,
      symptoms: (p['sym'] as List).cast<String>(),
      possibleCauses: (p['causes'] as List).cast<String>(),
      environmentalFactors: (p['env'] as List).cast<String>(),
      preventiveActions: (p['actions'] as List).cast<String>(),
      affectedRegions: (p['regions'] as List)
          .map((e) => AffectedRegion.fromJson(e as Map<String, dynamic>))
          .toList(),
      topPredictions: [
        ClassProbability(classLabel: p['name'] as String, probabilityPercent: p['conf'] as double, rank: 1),
      ],
      explainabilityAvailable: (p['regions'] as List).isNotEmpty,
      modelVersion: 'oliveshield-vision-demo-v1',
      inferenceMode: 'demo',
      isDemoMode: true,
      localImagePath: localPath,
    );
  }

  static DroneDashboardData droneDashboard(String farmId) {
    final now = DateTime.now();
    return DroneDashboardData(
      farmId: farmId,
      droneName: 'OliveShield UAV-Alpha (Simulated)',
      connectionStatus: 'Simulated Telemetry (MAVLink Stub Ready)',
      batteryPct: 78,
      lastInspection: now.subtract(const Duration(days: 2)),
      totalImagesCollected: 70,
      totalSuspiciousTrees: 14,
      missionStatus: 'completed',
      lastLatitude: 34.8136,
      lastLongitude: 10.7182,
      architectureNote:
          'Flight Controller (Pixhawk/ArduPilot via MAVLink) stabilizes flight; Raspberry Pi Companion Computer runs edge vision.',
      mavlinkReady: true,
      isSimulated: true,
      missions: [
        DroneMission(
          id: 'mission-uav-014',
          missionCode: 'UAV-014',
          farmId: farmId,
          droneName: 'OliveShield UAV-Alpha (Simulated)',
          flightController: 'Pixhawk 6C / ArduPilot (MAVLink Ready)',
          companionComputer: 'Raspberry Pi 5 Edge Vision',
          parcelName: 'North Grove Block A',
          status: 'completed',
          batteryPct: 78,
          altitudeM: 38.0,
          imagesCollected: 36,
          treesAnalyzed: 184,
          suspiciousTreesCount: 14,
          healthyCanopyPct: 87.5,
          stressedCanopyPct: 12.5,
          lastLatitude: 34.8136,
          lastLongitude: 10.7182,
          startedAt: now.subtract(const Duration(days: 2)),
          endedAt: now.subtract(const Duration(days: 2)),
          isSimulated: true,
          summary: 'Flagged Northeast humid pocket (approx. coordinates) for ground verification.',
        ),
      ],
      recentImages: const [
        DroneImageResult(
          id: 'dimg-001',
          missionId: 'mission-uav-014',
          filename: 'uav014_north_b2.jpg',
          estimatedTreeLat: 34.8138,
          estimatedTreeLon: 10.7176,
          geolocationPrecision: 'Approximate (non-RTK gimbal + altitude projection)',
          detectedIssue: 'Canopy Foliar Thinning / Possible Peacock Spot Zone',
          confidencePercent: 79.4,
          isSuspicious: true,
          zones: [],
          recommendations: ['Verify flagged trees on foot with close-up leaf scans.'],
        ),
      ],
    );
  }

  static List<AlertItem> alerts(String farmId) {
    final now = DateTime.now();
    return [
      AlertItem(
        alertId: 'alert-001',
        farmId: farmId,
        treeId: 'tree-ol-001',
        title: 'Suspected Disease Detected: Peacock Spot (OL-001)',
        description: '[Demo Mode] Leaf scan flagged Peacock Spot (87.4% confidence; severity Not estimated).',
        category: 'Suspected Disease Detected',
        severity: 'High',
        latitude: 34.8138,
        longitude: 10.7176,
        recommendedAction: 'Inspect OL-001 and 10 adjacent trees visually.',
        isRead: false,
        isSimulated: true,
        createdAt: now.subtract(const Duration(hours: 5)),
      ),
      AlertItem(
        alertId: 'alert-002',
        farmId: farmId,
        stationId: 'station-st01',
        title: 'High Environmental Risk: Foliar Fungal Pressure',
        description: '[Simulated Telemetry] 87.5% humidity and 10.5h leaf wetness favor Peacock Spot.',
        category: 'High Environmental Risk',
        severity: 'High',
        latitude: 34.8141,
        longitude: 10.7172,
        recommendedAction: 'Scout shaded lower canopies within 48 hours.',
        isRead: false,
        isSimulated: true,
        createdAt: now.subtract(const Duration(hours: 3)),
      ),
      AlertItem(
        alertId: 'alert-003',
        farmId: farmId,
        stationId: 'station-st03',
        title: 'Low Soil Moisture in South Terrace (ST03)',
        description: '[Simulated Telemetry] Station ST03 soil moisture dropped to 19.2%.',
        category: 'Low Soil Moisture',
        severity: 'Warning',
        latitude: 34.8096,
        longitude: 10.7165,
        recommendedAction: 'Inspect South Terrace drip emitters.',
        isRead: false,
        isSimulated: true,
        createdAt: now.subtract(const Duration(hours: 9)),
      ),
    ];
  }

  static List<HistoryRecord> history(String farmId) {
    final now = DateTime.now();
    return [
      HistoryRecord(
        recordId: 'scan-demo-001',
        recordType: 'leaf_scan',
        farmId: farmId,
        treeId: 'tree-ol-001',
        treeCode: 'OL-001',
        title: 'Peacock Spot – Leaf Scan',
        subtitle: 'Demo Mode • oliveshield-vision-demo-v1',
        statusBadge: '87.4% conf.',
        confidencePercent: 87.4,
        estimatedSeverity: 'Not estimated',
        diseaseName: 'Peacock Spot',
        isSimulated: true,
        createdAt: now.subtract(const Duration(hours: 5)),
        details: const {'scientific_name': 'Venturia oleagina'},
      ),
      HistoryRecord(
        recordId: 'mission-uav-014',
        recordType: 'drone_analysis',
        farmId: farmId,
        title: 'Drone UAV-014 – North Grove Block A',
        subtitle: '184 trees analyzed • 38m',
        statusBadge: '12.5% Stressed',
        isSimulated: true,
        createdAt: now.subtract(const Duration(days: 2)),
        details: const {'suspicious_trees_count': 14},
      ),
      HistoryRecord(
        recordId: 'risk-demo-001',
        recordType: 'risk_prediction',
        farmId: farmId,
        title: 'Environmental Risk – Flowering',
        subtitle: 'rule_based_baseline • 74.5/100',
        statusBadge: 'High',
        isSimulated: true,
        createdAt: now.subtract(const Duration(hours: 3)),
        details: const {'risk_score': 74.5},
      ),
    ];
  }

  static DashboardOverviewData dashboard(String farmId) {
    final f = farms().firstWhere((x) => x.farmId == farmId, orElse: () => farms().first);
    return DashboardOverviewData(
      farm: f,
      latestSensors: sensors(farmId).latest,
      riskOverview: riskAssessment(farmId),
      recentActivity: history(farmId),
      recentAlerts: alerts(farmId),
      unreadAlertsCount: 3,
      isDemoMode: true,
      isSimulatedSensors: true,
    );
  }
}
