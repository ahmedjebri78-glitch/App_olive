import 'package:dio/dio.dart';

import '../core/network/api_config.dart';

/// Shared Dio HTTP client with timeout, JWT token injection, and reachability tracking.
class ApiService {
  late Dio dio;
  String baseUrl;
  String? authToken;
  bool backendReachable = false;

  ApiService({String? baseUrl, this.authToken})
      : baseUrl = baseUrl ?? ApiConfig.defaultBaseUrl {
    dio = _createDio(this.baseUrl);
  }

  Dio _createDio(String url) {
    final instance = Dio(
      BaseOptions(
        baseUrl: url,
        connectTimeout: const Duration(seconds: 4),
        receiveTimeout: const Duration(seconds: 8),
        headers: {'Accept': 'application/json'},
      ),
    );
    instance.interceptors.add(
      InterceptorsWrapper(
        onRequest: (options, handler) {
          if (authToken != null && authToken!.isNotEmpty) {
            options.headers['Authorization'] = 'Bearer $authToken';
          }
          handler.next(options);
        },
      ),
    );
    return instance;
  }

  void updateBaseUrl(String newUrl) {
    baseUrl = newUrl.trim();
    dio = _createDio(baseUrl);
  }

  void setToken(String? token) {
    authToken = token;
  }

  Future<bool> checkHealth() async {
    try {
      final root = baseUrl.replaceAll(RegExp(r'/api/?$'), '');
      final resp = await Dio(BaseOptions(connectTimeout: const Duration(seconds: 3)))
          .get('$root/health');
      backendReachable = resp.statusCode == 200;
    } catch (_) {
      backendReachable = false;
    }
    return backendReachable;
  }
}
