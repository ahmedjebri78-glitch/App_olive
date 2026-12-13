import 'package:dio/dio.dart';

import '../models/drone_models.dart';
import 'api_service.dart';
import 'mock_data_provider.dart';

class DroneService {
  final ApiService api;

  DroneService(this.api);

  Future<DroneDashboardData> fetchDashboard(String farmId) async {
    try {
      final resp = await api.dio.get('/drone/dashboard', queryParameters: {'farm_id': farmId});
      api.backendReachable = true;
      return DroneDashboardData.fromJson(resp.data as Map<String, dynamic>);
    } catch (_) {
      api.backendReachable = false;
      return MockDataProvider.droneDashboard(farmId);
    }
  }

  Future<DroneMission> createSimulatedMission({
    required String farmId,
    required String parcelName,
    double altitudeM = 40.0,
  }) async {
    try {
      final resp = await api.dio.post(
        '/drone/missions',
        data: {
          'farm_id': farmId,
          'parcel_name': parcelName,
          'altitude_m': altitudeM,
        },
      );
      api.backendReachable = true;
      return DroneMission.fromJson(resp.data as Map<String, dynamic>);
    } catch (_) {
      return MockDataProvider.droneDashboard(farmId).missions.first;
    }
  }

  Future<DroneImageResult> uploadDroneImage({
    required String farmId,
    String? missionId,
    double altitudeM = 40.0,
    List<int>? imageBytes,
    String? filename,
  }) async {
    try {
      final form = <String, dynamic>{
        'farm_id': farmId,
        if (missionId != null) 'mission_id': missionId,
        'altitude_m': altitudeM.toString(),
        'rtk_available': 'false',
      };
      if (imageBytes != null && imageBytes.isNotEmpty) {
        form['file'] = MultipartFile.fromBytes(imageBytes, filename: filename ?? 'drone_uav.jpg');
      }
      final resp = await api.dio.post('/drone/images', data: FormData.fromMap(form));
      api.backendReachable = true;
      return DroneImageResult.fromJson(resp.data as Map<String, dynamic>);
    } catch (_) {
      return MockDataProvider.droneDashboard(farmId).recentImages.first;
    }
  }
}
