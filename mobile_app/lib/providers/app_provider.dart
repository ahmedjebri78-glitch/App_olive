import 'package:flutter/material.dart';

import '../core/constants/app_constants.dart';
import '../core/utils/local_storage.dart';
import '../models/alert_history_models.dart';
import '../models/auth_models.dart';
import '../models/chat_models.dart';
import '../models/disease_models.dart';
import '../models/drone_models.dart';
import '../models/farm_models.dart';
import '../models/risk_models.dart';
import '../models/sensor_models.dart';
import '../services/api_service.dart';
import '../services/auth_service.dart';
import '../services/chatbot_service.dart';
import '../services/disease_service.dart';
import '../services/drone_service.dart';
import '../services/farm_service.dart';
import '../services/risk_service.dart';
import '../services/sensor_service.dart';

/// Central application state provider coordinating auth, localization, API sync, and all modules.
class AppProvider extends ChangeNotifier {
  final LocalStorageService storage = LocalStorageService();
  late final ApiService api = ApiService();
  late final AuthService authService = AuthService(api);
  late final FarmService farmService = FarmService(api);
  late final DiseaseService diseaseService = DiseaseService(api);
  late final SensorService sensorService = SensorService(api);
  late final DroneService droneService = DroneService(api);
  late final RiskService riskService = RiskService(api);
  late final ChatbotService chatbotService = ChatbotService(api);

  Locale _locale = const Locale(AppConstants.defaultLanguageCode);
  Locale get locale => _locale;

  bool isInitialized = false;
  bool hasCompletedOnboarding = false;
  bool isAuthenticated = false;
  bool isDemoMode = true;
  bool isDarkMode = false;
  bool notificationsEnabled = true;
  bool locationPermissionEnabled = false;
  bool isLoading = false;
  bool isChatTyping = false;

  UserProfile? currentUser;
  String selectedFarmId = AppConstants.defaultFarmId;

  DashboardOverviewData? dashboard;
  List<FarmSummary> farms = [];
  FarmMapData? farmMap;
  List<OliveTreeSummary> trees = [];
  SensorLatestData? sensors;
  SensorHistorySeries? sensorHistory;
  String sensorHistoryRange = 'daily';
  RiskAssessment? riskAssessment;
  DroneDashboardData? droneDashboard;
  List<AlertItem> alerts = [];
  List<HistoryRecord> history = [];
  DiseaseAnalysisResult? latestScanResult;
  FarmReportData? latestReport;

  final List<ChatMessage> chatMessages = [];

  bool get isBackendOnline => api.backendReachable;
  int get unreadAlertsCount => alerts.where((a) => !a.isRead).length;

  Future<void> initialize() async {
    final lang = await storage.getLanguage();
    _locale = Locale(lang);
    hasCompletedOnboarding = await storage.getOnboarded();
    final savedUrl = await storage.getApiUrl();
    if (savedUrl != null && savedUrl.isNotEmpty) {
      api.updateBaseUrl(savedUrl);
    }
    final toggles = await storage.getToggles();
    isDemoMode = toggles['demo'] ?? true;
    isDarkMode = toggles['dark'] ?? false;
    notificationsEnabled = toggles['notifications'] ?? true;
    locationPermissionEnabled = toggles['location'] ?? false;

    final token = await storage.getToken();
    if (token != null && token.isNotEmpty) {
      api.setToken(token);
      final me = await authService.fetchMe();
      if (me != null) {
        currentUser = me;
        isAuthenticated = true;
      } else if (token == 'offline-demo-token') {
        final demo = await authService.demoLogin();
        currentUser = demo.user;
        isAuthenticated = true;
      }
    }

    _seedWelcomeChat();
    isInitialized = true;
    notifyListeners();

    if (isAuthenticated) {
      await refreshAll();
    }
  }

  void _seedWelcomeChat() {
    if (chatMessages.isNotEmpty) return;
    chatMessages.add(
      ChatMessage(
        id: 'welcome-01',
        isUser: false,
        text: _locale.languageCode == 'ar'
            ? 'مرحباً بك في مساعد OliveShield AI! اسألني عن أمراض الزيتون، المستشعرات، أو نتائج الفحص.'
            : (_locale.languageCode == 'en'
                ? 'Welcome to OliveShield AI Assistant! Ask me about olive diseases, sensor telemetry, or your latest diagnosis.'
                : 'Bienvenue dans OliveShield AI Assistant ! Posez vos questions sur les maladies de l\'olivier, vos capteurs ou votre dernière analyse.'),
        timestamp: DateTime.now(),
        language: _locale.languageCode,
        isDemoMode: true,
      ),
    );
  }

  Future<void> completeOnboarding() async {
    hasCompletedOnboarding = true;
    await storage.setOnboarded(true);
    notifyListeners();
  }

  Future<void> setLanguage(String code) async {
    _locale = Locale(code);
    await storage.setLanguage(code);
    notifyListeners();
  }

  Future<void> setToggle(String key, bool val) async {
    await storage.setToggle(key, val);
    if (key == 'demo') isDemoMode = val;
    if (key == 'dark') isDarkMode = val;
    if (key == 'notifications') notificationsEnabled = val;
    if (key == 'location') locationPermissionEnabled = val;
    notifyListeners();
  }

  Future<void> updateBackendUrl(String url) async {
    api.updateBaseUrl(url);
    await storage.setApiUrl(url.trim());
    await api.checkHealth();
    await refreshAll();
  }

  Future<void> loginWithDemo() async {
    final session = await authService.demoLogin();
    currentUser = session.user;
    isAuthenticated = true;
    isDemoMode = true;
    await storage.setToken(session.accessToken);
    notifyListeners();
    await refreshAll();
  }

  Future<String?> login(String email, String password) async {
    try {
      final session = await authService.login(email, password);
      currentUser = session.user;
      isAuthenticated = true;
      await storage.setToken(session.accessToken);
      notifyListeners();
      await refreshAll();
      return null;
    } catch (e) {
      return 'Login failed: check backend connection or credentials.';
    }
  }

  Future<String?> register({
    required String fullName,
    required String email,
    required String password,
    required String farmName,
    required String farmLocation,
  }) async {
    try {
      final session = await authService.register(
        fullName: fullName,
        email: email,
        password: password,
        preferredLanguage: _locale.languageCode,
        farmName: farmName,
        farmLocation: farmLocation,
      );
      currentUser = session.user;
      isAuthenticated = true;
      await storage.setToken(session.accessToken);
      notifyListeners();
      await refreshAll();
      return null;
    } catch (e) {
      return 'Registration failed: check backend connection or email.';
    }
  }

  Future<void> logout() async {
    currentUser = null;
    isAuthenticated = false;
    api.setToken(null);
    await storage.setToken(null);
    notifyListeners();
  }

  Future<void> selectFarm(String farmId) async {
    selectedFarmId = farmId;
    await refreshAll();
  }

  Future<void> refreshAll() async {
    isLoading = true;
    notifyListeners();
    try {
      await api.checkHealth();
      final results = await Future.wait([
        farmService.fetchFarms(),
        farmService.fetchDashboard(selectedFarmId),
        farmService.fetchFarmMap(selectedFarmId),
        farmService.fetchTrees(selectedFarmId),
        sensorService.fetchLatest(selectedFarmId),
        sensorService.fetchHistory(selectedFarmId, range: sensorHistoryRange),
        riskService.fetchCurrent(selectedFarmId),
        droneService.fetchDashboard(selectedFarmId),
        farmService.fetchAlerts(selectedFarmId),
        farmService.fetchHistory(selectedFarmId),
      ]);
      farms = results[0] as List<FarmSummary>;
      dashboard = results[1] as DashboardOverviewData;
      farmMap = results[2] as FarmMapData;
      trees = results[3] as List<OliveTreeSummary>;
      sensors = results[4] as SensorLatestData;
      sensorHistory = results[5] as SensorHistorySeries;
      riskAssessment = results[6] as RiskAssessment;
      droneDashboard = results[7] as DroneDashboardData;
      alerts = results[8] as List<AlertItem>;
      history = results[9] as List<HistoryRecord>;
    } finally {
      isLoading = false;
      notifyListeners();
    }
  }

  Future<DiseaseAnalysisResult> analyzeTreeImage({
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
    final result = await diseaseService.analyzeImage(
      farmId: selectedFarmId,
      plantPart: plantPart,
      treeId: treeId,
      latitude: latitude,
      longitude: longitude,
      farmerObservations: farmerObservations,
      imagePath: imagePath,
      imageBytes: imageBytes,
      filename: filename,
      demoSampleKey: demoSampleKey,
    );
    latestScanResult = result;
    alerts = await farmService.fetchAlerts(selectedFarmId);
    history = await farmService.fetchHistory(selectedFarmId);
    trees = await farmService.fetchTrees(selectedFarmId);
    notifyListeners();
    return result;
  }

  Future<void> simulateSensorScenario(String scenario) async {
    await sensorService.simulateScenario(selectedFarmId, scenario);
    sensors = await sensorService.fetchLatest(selectedFarmId);
    sensorHistory = await sensorService.fetchHistory(selectedFarmId, range: sensorHistoryRange);
    riskAssessment = await riskService.fetchCurrent(selectedFarmId);
    alerts = await farmService.fetchAlerts(selectedFarmId);
    dashboard = await farmService.fetchDashboard(selectedFarmId);
    notifyListeners();
  }

  Future<void> switchSensorHistoryRange(String range) async {
    sensorHistoryRange = range;
    sensorHistory = await sensorService.fetchHistory(selectedFarmId, range: range);
    notifyListeners();
  }

  Future<void> evaluateCustomRisk({
    required double temperatureC,
    required double humidityPct,
    required double rainfallMm72h,
    required double leafWetnessHours,
    required double soilMoisturePct,
    required String growthStage,
  }) async {
    riskAssessment = await riskService.evaluateCustom(
      farmId: selectedFarmId,
      temperatureC: temperatureC,
      humidityPct: humidityPct,
      rainfallMm72h: rainfallMm72h,
      leafWetnessHours: leafWetnessHours,
      soilMoisturePct: soilMoisturePct,
      growthStage: growthStage,
    );
    history = await farmService.fetchHistory(selectedFarmId);
    alerts = await farmService.fetchAlerts(selectedFarmId);
    notifyListeners();
  }

  Future<void> launchSimulatedDroneMission(String parcelName, double altitudeM) async {
    await droneService.createSimulatedMission(
      farmId: selectedFarmId,
      parcelName: parcelName,
      altitudeM: altitudeM,
    );
    droneDashboard = await droneService.fetchDashboard(selectedFarmId);
    alerts = await farmService.fetchAlerts(selectedFarmId);
    history = await farmService.fetchHistory(selectedFarmId);
    notifyListeners();
  }

  Future<DroneImageResult> analyzeDroneImage({
    List<int>? imageBytes,
    String? filename,
    double altitudeM = 40.0,
  }) async {
    final res = await droneService.uploadDroneImage(
      farmId: selectedFarmId,
      altitudeM: altitudeM,
      imageBytes: imageBytes,
      filename: filename,
    );
    droneDashboard = await droneService.fetchDashboard(selectedFarmId);
    farmMap = await farmService.fetchFarmMap(selectedFarmId);
    alerts = await farmService.fetchAlerts(selectedFarmId);
    notifyListeners();
    return res;
  }

  Future<OliveTreeSummary> registerTree({
    String? treeCode,
    required double latitude,
    required double longitude,
    required String cultivar,
    required String healthStatus,
    String notes = '',
  }) async {
    final created = await farmService.createTree(
      farmId: selectedFarmId,
      treeCode: treeCode,
      latitude: latitude,
      longitude: longitude,
      cultivar: cultivar,
      healthStatus: healthStatus,
      notes: notes,
    );
    trees = await farmService.fetchTrees(selectedFarmId);
    farmMap = await farmService.fetchFarmMap(selectedFarmId);
    notifyListeners();
    return created;
  }

  Future<void> markAlertRead(String alertId) async {
    alerts = alerts.map((a) => a.alertId == alertId ? a.copyWith(isRead: true) : a).toList();
    notifyListeners();
    await farmService.markAlertRead(alertId);
  }

  Future<void> sendChatMessage(String text, {String preferredLanguage = 'auto'}) async {
    chatMessages.add(
      ChatMessage(
        id: 'u-${DateTime.now().millisecondsSinceEpoch}',
        isUser: true,
        text: text,
        timestamp: DateTime.now(),
      ),
    );
    isChatTyping = true;
    notifyListeners();

    final reply = await chatbotService.sendMessage(
      message: text,
      farmId: selectedFarmId,
      preferredLanguage: preferredLanguage,
    );
    isChatTyping = false;
    chatMessages.add(
      ChatMessage(
        id: 'a-${DateTime.now().millisecondsSinceEpoch}',
        isUser: false,
        text: reply.reply,
        timestamp: DateTime.now(),
        language: reply.detectedLanguage,
        isDemoMode: reply.isDemoMode,
        ragSources: reply.ragSources,
        safetyNote: reply.safetyNote,
      ),
    );
    notifyListeners();
  }

  Future<void> clearChat() async {
    chatMessages.clear();
    _seedWelcomeChat();
    notifyListeners();
    await chatbotService.clearHistory(selectedFarmId);
  }

  Future<FarmReportData> generateReport() async {
    final rep = await farmService.fetchReport(selectedFarmId);
    latestReport = rep;
    notifyListeners();
    return rep;
  }
}
