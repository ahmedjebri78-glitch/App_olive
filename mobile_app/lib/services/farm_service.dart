import '../models/alert_history_models.dart';
import '../models/farm_models.dart';
import 'api_service.dart';
import 'mock_data_provider.dart';

class FarmService {
  final ApiService api;

  FarmService(this.api);

  Future<List<FarmSummary>> fetchFarms() async {
    try {
      final resp = await api.dio.get('/farms');
      api.backendReachable = true;
      return (resp.data as List)
          .map((e) => FarmSummary.fromJson(e as Map<String, dynamic>))
          .toList();
    } catch (_) {
      api.backendReachable = false;
      return MockDataProvider.farms();
    }
  }

  Future<DashboardOverviewData> fetchDashboard(String farmId) async {
    try {
      final resp = await api.dio.get('/dashboard/overview', queryParameters: {'farm_id': farmId});
      api.backendReachable = true;
      return DashboardOverviewData.fromJson(resp.data as Map<String, dynamic>);
    } catch (_) {
      api.backendReachable = false;
      return MockDataProvider.dashboard(farmId);
    }
  }

  Future<FarmMapData> fetchFarmMap(String farmId) async {
    try {
      final resp = await api.dio.get('/farms/map', queryParameters: {'farm_id': farmId});
      api.backendReachable = true;
      return FarmMapData.fromJson(resp.data as Map<String, dynamic>);
    } catch (_) {
      api.backendReachable = false;
      final f = MockDataProvider.farms().first;
      return FarmMapData(
        farm: f,
        trees: MockDataProvider.trees(farmId),
        stations: f.stations,
        droneZones: const [],
        recentDetections: const [],
      );
    }
  }

  Future<List<OliveTreeSummary>> fetchTrees(String farmId) async {
    try {
      final resp = await api.dio.get('/trees', queryParameters: {'farm_id': farmId});
      api.backendReachable = true;
      return (resp.data as List)
          .map((e) => OliveTreeSummary.fromJson(e as Map<String, dynamic>))
          .toList();
    } catch (_) {
      return MockDataProvider.trees(farmId);
    }
  }

  Future<OliveTreeSummary> createTree({
    required String farmId,
    String? treeCode,
    required double latitude,
    required double longitude,
    String cultivar = 'Chemlali',
    String healthStatus = 'Healthy',
    String notes = '',
  }) async {
    try {
      final resp = await api.dio.post(
        '/trees',
        data: {
          'farm_id': farmId,
          if (treeCode != null && treeCode.isNotEmpty) 'tree_code': treeCode,
          'latitude': latitude,
          'longitude': longitude,
          'cultivar': cultivar,
          'health_status': healthStatus,
          'notes': notes,
        },
      );
      api.backendReachable = true;
      return OliveTreeSummary.fromJson(resp.data as Map<String, dynamic>);
    } catch (_) {
      return OliveTreeSummary(
        id: 'tree-local-${DateTime.now().millisecondsSinceEpoch}',
        treeCode: treeCode?.isNotEmpty == true ? treeCode! : 'OL-NEW',
        farmId: farmId,
        latitude: latitude,
        longitude: longitude,
        cultivar: cultivar,
        healthStatus: healthStatus,
        latestDiagnosis: 'Registered (Offline Demo)',
        notes: notes,
        isSimulated: true,
      );
    }
  }

  Future<OliveTreeDetail> fetchTreeDetail(String treeId) async {
    try {
      final resp = await api.dio.get('/trees/$treeId');
      api.backendReachable = true;
      return OliveTreeDetail.fromJson(resp.data as Map<String, dynamic>);
    } catch (_) {
      final t = MockDataProvider.trees('farm-sfax-01').firstWhere(
        (x) => x.id == treeId || x.treeCode == treeId,
        orElse: () => MockDataProvider.trees('farm-sfax-01').first,
      );
      return OliveTreeDetail(
        tree: t,
        farmName: 'Domaine El Zeitoun – Parcelle Nord',
        analyses: const [],
        environmentalContext: {
          'temperature_c': 18.2,
          'humidity_pct': 87.5,
          'soil_moisture_pct': 34.0,
          'leaf_wetness_hours': 10.5,
          'is_simulated': true,
        },
        monitoringHistory: const [],
      );
    }
  }

  Future<OliveTreeSummary?> addTreeNote(String treeId, String note) async {
    try {
      final resp = await api.dio.post('/trees/$treeId/notes', data: {'note': note});
      api.backendReachable = true;
      return OliveTreeSummary.fromJson(resp.data as Map<String, dynamic>);
    } catch (_) {
      return null;
    }
  }

  Future<List<AlertItem>> fetchAlerts(String farmId) async {
    try {
      final resp = await api.dio.get('/alerts', queryParameters: {'farm_id': farmId});
      api.backendReachable = true;
      return (resp.data as List)
          .map((e) => AlertItem.fromJson(e as Map<String, dynamic>))
          .toList();
    } catch (_) {
      return MockDataProvider.alerts(farmId);
    }
  }

  Future<void> markAlertRead(String alertId) async {
    try {
      await api.dio.post('/alerts/$alertId/read');
    } catch (_) {}
  }

  Future<List<HistoryRecord>> fetchHistory(
    String farmId, {
    String? recordType,
    String? treeId,
    String? disease,
  }) async {
    try {
      final resp = await api.dio.get(
        '/history',
        queryParameters: {
          'farm_id': farmId,
          if (recordType != null) 'record_type': recordType,
          if (treeId != null) 'tree_id': treeId,
          if (disease != null && disease.isNotEmpty) 'disease': disease,
        },
      );
      api.backendReachable = true;
      return (resp.data as List)
          .map((e) => HistoryRecord.fromJson(e as Map<String, dynamic>))
          .toList();
    } catch (_) {
      return MockDataProvider.history(farmId);
    }
  }

  Future<FarmReportData> fetchReport(String farmId) async {
    try {
      final resp = await api.dio.get('/reports/summary', queryParameters: {'farm_id': farmId});
      api.backendReachable = true;
      return FarmReportData.fromJson(resp.data as Map<String, dynamic>);
    } catch (_) {
      final f = MockDataProvider.farms().first;
      final s = MockDataProvider.sensors(farmId).latest;
      final r = MockDataProvider.riskAssessment(farmId);
      return FarmReportData(
        generatedAt: DateTime.now(),
        farm: f,
        treesAnalyzedCount: 2,
        suspectedDiseasesSummary: const [
          {'disease': 'Peacock Spot', 'count': 1}
        ],
        latestEnvironmentalConditions: s,
        latestRiskAssessment: r,
        droneInspectionsSummary: MockDataProvider.droneDashboard(farmId).missions,
        recentAlerts: MockDataProvider.alerts(farmId),
        dataProvenanceNote:
            'Offline Demo Report: Sensor telemetry is Simulated and AI predictions are Demo Mode.',
        markdownReport:
            '# OliveShield AI Monitoring Report — ${f.name}\n\n- Simulated Sensors: ${s.temperatureC}°C, RH ${s.humidityPct}%\n- Environmental Risk: ${r.riskLevel} (${r.riskScore}/100)\n',
      );
    }
  }
}
