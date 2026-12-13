import 'package:shared_preferences/shared_preferences.dart';

/// Lightweight local persistence for preferences, onboarding flag, and auth token.
class LocalStorageService {
  static const _kLanguage = 'oliveshield_lang';
  static const _kOnboarded = 'oliveshield_onboarded';
  static const _kToken = 'oliveshield_jwt';
  static const _kApiUrl = 'oliveshield_api_url';
  static const _kDemoMode = 'oliveshield_demo_mode';
  static const _kDarkMode = 'oliveshield_dark_mode';
  static const _kNotifications = 'oliveshield_notifications';
  static const _kLocationEnabled = 'oliveshield_location';

  Future<String> getLanguage() async {
    final prefs = await SharedPreferences.getInstance();
    return prefs.getString(_kLanguage) ?? 'fr';
  }

  Future<void> setLanguage(String code) async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString(_kLanguage, code);
  }

  Future<bool> getOnboarded() async {
    final prefs = await SharedPreferences.getInstance();
    return prefs.getBool(_kOnboarded) ?? false;
  }

  Future<void> setOnboarded(bool v) async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setBool(_kOnboarded, v);
  }

  Future<String?> getToken() async {
    final prefs = await SharedPreferences.getInstance();
    return prefs.getString(_kToken);
  }

  Future<void> setToken(String? token) async {
    final prefs = await SharedPreferences.getInstance();
    if (token == null) {
      await prefs.remove(_kToken);
    } else {
      await prefs.setString(_kToken, token);
    }
  }

  Future<String?> getApiUrl() async {
    final prefs = await SharedPreferences.getInstance();
    return prefs.getString(_kApiUrl);
  }

  Future<void> setApiUrl(String url) async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString(_kApiUrl, url);
  }

  Future<Map<String, bool>> getToggles() async {
    final prefs = await SharedPreferences.getInstance();
    return {
      'demo': prefs.getBool(_kDemoMode) ?? true,
      'dark': prefs.getBool(_kDarkMode) ?? false,
      'notifications': prefs.getBool(_kNotifications) ?? true,
      'location': prefs.getBool(_kLocationEnabled) ?? false,
    };
  }

  Future<void> setToggle(String key, bool val) async {
    final prefs = await SharedPreferences.getInstance();
    final map = {
      'demo': _kDemoMode,
      'dark': _kDarkMode,
      'notifications': _kNotifications,
      'location': _kLocationEnabled,
    };
    final prefKey = map[key];
    if (prefKey != null) await prefs.setBool(prefKey, val);
  }
}
