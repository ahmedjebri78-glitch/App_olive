import 'dart:typed_data';
import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../../features/authentication/login_screen.dart';
import '../../features/authentication/register_screen.dart';
import '../../features/chatbot/chatbot_screen.dart';
import '../../features/dashboard/home_dashboard_screen.dart';
import '../../features/disease_detection/diagnosis_details_screen.dart';
import '../../features/disease_detection/scan_screen.dart';
import '../../features/drone/drone_monitoring_screen.dart';
import '../../features/farm_map/farm_hub_screen.dart';
import '../../features/farm_map/farm_map_screen.dart';
import '../../features/history/history_screen.dart';
import '../../features/monitoring/monitoring_screen.dart';
import '../../features/notifications/notifications_screen.dart';
import '../../features/onboarding/onboarding_screen.dart';
import '../../features/onboarding/splash_screen.dart';
import '../../features/profile/profile_screen.dart';
import '../../features/profile/reports_screen.dart';
import '../../features/profile/settings_screen.dart';
import '../../features/risk_prediction/risk_prediction_screen.dart';
import '../../features/tree_management/tree_details_screen.dart';
import '../../models/disease_models.dart';
import '../../services/mock_data_provider.dart';
import '../../widgets/navigation/main_shell.dart';

final GlobalKey<NavigatorState> _rootNavigatorKey = GlobalKey<NavigatorState>();

class AppRouter {
  static GoRouter createRouter() {
    return GoRouter(
      navigatorKey: _rootNavigatorKey,
      initialLocation: '/splash',
      routes: [
        GoRoute(path: '/splash', builder: (_, __) => const SplashScreen()),
        GoRoute(path: '/onboarding', builder: (_, __) => const OnboardingScreen()),
        GoRoute(path: '/login', builder: (_, __) => const LoginScreen()),
        GoRoute(path: '/register', builder: (_, __) => const RegisterScreen()),

        // 5-Tab Main Bottom Navigation Shell
        StatefulShellRoute.indexedStack(
          builder: (_, __, shell) => MainShell(navigationShell: shell),
          branches: [
            StatefulShellBranch(
              routes: [
                GoRoute(path: '/home', builder: (_, __) => const HomeDashboardScreen()),
              ],
            ),
            StatefulShellBranch(
              routes: [
                GoRoute(
                  path: '/scan',
                  builder: (_, state) => ScanScreen(
                    preselectedTreeId: state.uri.queryParameters['treeId'],
                  ),
                ),
              ],
            ),
            StatefulShellBranch(
              routes: [
                GoRoute(path: '/farm', builder: (_, __) => const FarmHubScreen()),
              ],
            ),
            StatefulShellBranch(
              routes: [
                GoRoute(path: '/assistant', builder: (_, __) => const ChatbotScreen()),
              ],
            ),
            StatefulShellBranch(
              routes: [
                GoRoute(path: '/profile', builder: (_, __) => const ProfileScreen()),
              ],
            ),
          ],
        ),

        // Secondary & Detail Screens (18 total screens covered)
        GoRoute(
          path: '/diagnosis',
          parentNavigatorKey: _rootNavigatorKey,
          builder: (_, state) {
            final extra = state.extra as Map<String, dynamic>?;
            final res = extra?['result'] as DiseaseAnalysisResult? ??
                MockDataProvider.demoDiseaseResult('peacock_spot', 'farm-sfax-01', 'leaf');
            final bytes = extra?['bytes'] as Uint8List?;
            return DiagnosisDetailsScreen(result: res, imageBytes: bytes);
          },
        ),
        GoRoute(
          path: '/monitoring',
          parentNavigatorKey: _rootNavigatorKey,
          builder: (_, __) => const MonitoringScreen(),
        ),
        GoRoute(
          path: '/risk',
          parentNavigatorKey: _rootNavigatorKey,
          builder: (_, __) => const RiskPredictionScreen(),
        ),
        GoRoute(
          path: '/drone',
          parentNavigatorKey: _rootNavigatorKey,
          builder: (_, __) => const DroneMonitoringScreen(),
        ),
        GoRoute(
          path: '/farm-map',
          parentNavigatorKey: _rootNavigatorKey,
          builder: (_, __) => const FarmMapScreen(),
        ),
        GoRoute(
          path: '/trees/:treeId',
          parentNavigatorKey: _rootNavigatorKey,
          builder: (_, state) => TreeDetailsScreen(
            treeId: state.pathParameters['treeId'] ?? 'tree-ol-001',
          ),
        ),
        GoRoute(
          path: '/history',
          parentNavigatorKey: _rootNavigatorKey,
          builder: (_, __) => const HistoryScreen(),
        ),
        GoRoute(
          path: '/notifications',
          parentNavigatorKey: _rootNavigatorKey,
          builder: (_, __) => const NotificationsScreen(),
        ),
        GoRoute(
          path: '/reports',
          parentNavigatorKey: _rootNavigatorKey,
          builder: (_, __) => const ReportsScreen(),
        ),
        GoRoute(
          path: '/settings',
          parentNavigatorKey: _rootNavigatorKey,
          builder: (_, __) => const SettingsScreen(),
        ),
      ],
    );
  }
}
