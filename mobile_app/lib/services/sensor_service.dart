import '../models/sensor_models.dart';
import 'api_service.dart';
import 'mock_data_provider.dart';

class SensorService {
  final ApiService api;

  SensorService(this.api);

  Future<SensorLatestData> fetchLatest(String farmId) async {
    try {
      final resp = await api.dio.get('/sensors/latest', queryParameters: {'farm_id': farmId});
      api.backendReachable = true;
      return SensorLatestData.fromJson(resp.data as Map<String, dynamic>);
    } catch (_) {
      api.backendReachable = false;
      return MockDataProvider.sensors(farmId);
    }
  }

  Future<SensorHistorySeries> fetchHistory(String farmId, {String range = 'daily'}) async {
    try {
      final resp = await api.dio.get(
        '/sensors/history',
        queryParameters: {'farm_id': farmId, 'range': range},
      );
      api.backendReachable = true;
      return SensorHistorySeries.fromJson(resp.data as Map<String, dynamic>);
    } catch (_) {
      return MockDataProvider.sensorHistory(farmId, range);
    }
  }

  Future<SensorReading> simulateScenario(String farmId, String scenario) async {
    try {
      final resp = await api.dio.post(
        '/sensors/simulate',
        data: {'farm_id': farmId, 'scenario': scenario},
      );
      api.backendReachable = true;
      return SensorReading.fromJson(resp.data as Map<String, dynamic>);
    } catch (_) {
      return MockDataProvider.sensors(farmId, scenario: scenario).latest;
    }
  }
}
