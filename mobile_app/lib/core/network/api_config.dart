import 'package:flutter/foundation.dart';

/// Backend REST base URL configuration (no secrets stored in Flutter).
class ApiConfig {
  static String get defaultBaseUrl {
    const fromEnv = String.fromEnvironment('OLIVESHIELD_API_URL', defaultValue: '');
    if (fromEnv.isNotEmpty) return fromEnv;
    if (kIsWeb) return 'http://127.0.0.1:8000/api';
    if (defaultTargetPlatform == TargetPlatform.android) {
      return 'http://10.0.2.2:8000/api';
    }
    return 'http://127.0.0.1:8000/api';
  }
}
