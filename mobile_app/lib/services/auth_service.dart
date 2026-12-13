import '../models/auth_models.dart';
import 'api_service.dart';
import 'mock_data_provider.dart';

class AuthService {
  final ApiService api;

  AuthService(this.api);

  Future<AuthSession> demoLogin() async {
    try {
      final resp = await api.dio.post('/auth/demo-login');
      api.backendReachable = true;
      final session = AuthSession.fromJson(resp.data as Map<String, dynamic>);
      api.setToken(session.accessToken);
      return session;
    } catch (_) {
      api.backendReachable = false;
      return AuthSession(accessToken: 'offline-demo-token', user: MockDataProvider.demoUser());
    }
  }

  Future<AuthSession> login(String email, String password) async {
    final resp = await api.dio.post(
      '/auth/login',
      data: {'email': email, 'password': password},
    );
    api.backendReachable = true;
    final session = AuthSession.fromJson(resp.data as Map<String, dynamic>);
    api.setToken(session.accessToken);
    return session;
  }

  Future<AuthSession> register({
    required String fullName,
    required String email,
    required String password,
    required String preferredLanguage,
    required String farmName,
    required String farmLocation,
  }) async {
    final resp = await api.dio.post(
      '/auth/register',
      data: {
        'full_name': fullName,
        'email': email,
        'password': password,
        'preferred_language': preferredLanguage,
        'farm_name': farmName,
        'farm_location': farmLocation,
      },
    );
    api.backendReachable = true;
    final session = AuthSession.fromJson(resp.data as Map<String, dynamic>);
    api.setToken(session.accessToken);
    return session;
  }

  Future<UserProfile?> fetchMe() async {
    try {
      final resp = await api.dio.get('/auth/me');
      api.backendReachable = true;
      return UserProfile.fromJson(resp.data as Map<String, dynamic>);
    } catch (_) {
      return null;
    }
  }

  Future<UserProfile> updateProfile({
    String? fullName,
    String? preferredLanguage,
    String? farmName,
    String? farmLocation,
  }) async {
    try {
      final resp = await api.dio.patch(
        '/auth/profile',
        data: {
          if (fullName != null) 'full_name': fullName,
          if (preferredLanguage != null) 'preferred_language': preferredLanguage,
          if (farmName != null) 'farm_name': farmName,
          if (farmLocation != null) 'farm_location': farmLocation,
        },
      );
      api.backendReachable = true;
      return UserProfile.fromJson(resp.data as Map<String, dynamic>);
    } catch (_) {
      final d = MockDataProvider.demoUser();
      return UserProfile(
        id: d.id,
        fullName: fullName ?? d.fullName,
        email: d.email,
        preferredLanguage: preferredLanguage ?? d.preferredLanguage,
        farmName: farmName ?? d.farmName,
        farmLocation: farmLocation ?? d.farmLocation,
        isDemoUser: true,
      );
    }
  }
}
