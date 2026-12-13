import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

import 'core/localization/app_localizations.dart';
import 'core/routing/app_router.dart';
import 'core/theme/app_theme.dart';
import 'providers/app_provider.dart';

class OliveShieldApp extends StatefulWidget {
  const OliveShieldApp({super.key});

  @override
  State<OliveShieldApp> createState() => _OliveShieldAppState();
}

class _OliveShieldAppState extends State<OliveShieldApp> {
  late final GoRouter _router = AppRouter.createRouter();

  @override
  Widget build(BuildContext context) {
    final app = context.watch<AppProvider>();

    return MaterialApp.router(
      title: 'OliveShield AI',
      debugShowCheckedModeBanner: false,
      theme: AppTheme.lightTheme,
      darkTheme: AppTheme.darkTheme,
      themeMode: app.isDarkMode ? ThemeMode.dark : ThemeMode.light,
      locale: app.locale,
      supportedLocales: const [
        Locale('fr'),
        Locale('ar'),
        Locale('en'),
      ],
      localizationsDelegates: const [
        AppLocalizations.delegate,
        GlobalMaterialLocalizations.delegate,
        GlobalWidgetsLocalizations.delegate,
        GlobalCupertinoLocalizations.delegate,
      ],
      routerConfig: _router,
    );
  }
}
