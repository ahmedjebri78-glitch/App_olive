import '../models/risk_models.dart';
import 'api_service.dart';
import 'mock_data_provider.dart';

class RiskService {
  final ApiService api;

  RiskService(this.api);

  Future<RiskAssessment> fetchCurrent(String farmId) async {
    try {
      final resp = await api.dio.get('/risk/assessment', queryParameters: {'farm_id': farmId});
      api.backendReachable = true;
      return RiskAssessment.fromJson(resp.data as Map<String, dynamic>);
    } catch (_) {
      api.backendReachable = false;
      return MockDataProvider.riskAssessment(farmId);
    }
  }

  Future<RiskAssessment> evaluateCustom({
    required String farmId,
    required double temperatureC,
    required double humidityPct,
    required double rainfallMm72h,
    required double leafWetnessHours,
    required double soilMoisturePct,
    required String growthStage,
    List<String> observedDiseases = const [],
  }) async {
    try {
      final resp = await api.dio.post(
        '/risk/assessment',
        data: {
          'farm_id': farmId,
          'temperature_c': temperatureC,
          'humidity_pct': humidityPct,
          'rainfall_mm_72h': rainfallMm72h,
          'leaf_wetness_hours': leafWetnessHours,
          'soil_moisture_pct': soilMoisturePct,
          'growth_stage': growthStage,
          'observed_diseases': observedDiseases,
        },
      );
      api.backendReachable = true;
      return RiskAssessment.fromJson(resp.data as Map<String, dynamic>);
    } catch (_) {
      return MockDataProvider.riskAssessment(farmId);
    }
  }
}
