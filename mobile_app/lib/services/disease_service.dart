import 'package:dio/dio.dart';

import '../models/disease_models.dart';
import 'api_service.dart';
import 'mock_data_provider.dart';

class DiseaseService {
  final ApiService api;

  DiseaseService(this.api);

  Future<DiseaseAnalysisResult> analyzeImage({
    required String farmId,
    required String plantPart,
    String? treeId,
    double? latitude,
    double? longitude,
    String farmerObservations = '',
    String? imagePath,
    List<int>? imageBytes,
    String? filename,
    String? demoSampleKey,
  }) async {
    try {
      final formMap = <String, dynamic>{
        'farm_id': farmId,
        'plant_part': plantPart,
        if (treeId != null && treeId.isNotEmpty) 'tree_id': treeId,
        if (latitude != null) 'latitude': latitude.toString(),
        if (longitude != null) 'longitude': longitude.toString(),
        if (farmerObservations.isNotEmpty) 'farmer_observations': farmerObservations,
        if (demoSampleKey != null) 'demo_sample_key': demoSampleKey,
      };
      if (imageBytes != null && imageBytes.isNotEmpty) {
        formMap['file'] = MultipartFile.fromBytes(
          imageBytes,
          filename: filename ?? 'olive_capture.jpg',
        );
      } else if (imagePath != null && imagePath.isNotEmpty) {
        formMap['file'] = await MultipartFile.fromFile(imagePath, filename: filename ?? 'olive_capture.jpg');
      }

      final resp = await api.dio.post('/disease/analyze', data: FormData.fromMap(formMap));
      api.backendReachable = true;
      return DiseaseAnalysisResult.fromJson(
        resp.data as Map<String, dynamic>,
        localImagePath: imagePath,
      );
    } catch (_) {
      api.backendReachable = false;
      return MockDataProvider.demoDiseaseResult(
        demoSampleKey ?? 'peacock_spot',
        farmId,
        plantPart,
        treeId: treeId,
        localPath: imagePath,
      );
    }
  }
}
