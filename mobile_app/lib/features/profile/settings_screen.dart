import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

import '../../core/localization/app_localizations.dart';
import '../../core/theme/app_theme.dart';
import '../../providers/app_provider.dart';
import '../../widgets/common/common_widgets.dart';

class SettingsScreen extends StatefulWidget {
  const SettingsScreen({super.key});

  @override
  State<SettingsScreen> createState() => _SettingsScreenState();
}

class _SettingsScreenState extends State<SettingsScreen> {
  late TextEditingController _urlCtrl;

  @override
  void initState() {
    super.initState();
    _urlCtrl = TextEditingController(text: context.read<AppProvider>().api.baseUrl);
  }

  @override
  void dispose() {
    _urlCtrl.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final loc = AppLocalizations.of(context);
    final app = context.watch<AppProvider>();

    return Scaffold(
      appBar: AppBar(title: Text(loc.t('settings'))),
      body: ListView(
        padding: const EdgeInsets.fromLTRB(16, 12, 16, 28),
        children: [
          Card(
            child: Padding(
              padding: const EdgeInsets.all(14),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  SectionHeader(title: loc.t('language')),
                  SegmentedButton<String>(
                    segments: const [
                      ButtonSegment(value: 'fr', label: Text('Français')),
                      ButtonSegment(value: 'ar', label: Text('العربية (RTL)')),
                      ButtonSegment(value: 'en', label: Text('English')),
                    ],
                    selected: {app.locale.languageCode},
                    onSelectionChanged: (s) => app.setLanguage(s.first),
                  ),
                ],
              ),
            ),
          ),

          const SizedBox(height: 12),

          Card(
            child: Column(
              children: [
                SwitchListTile(
                  title: const Text('Demo Mode'),
                  subtitle: const Text('Use simulated telemetry and demo AI models when hardware/keys are absent'),
                  value: app.isDemoMode,
                  activeThumbColor: AppTheme.primary,
                  onChanged: (v) => app.setToggle('demo', v),
                ),
                const Divider(height: 1),
                SwitchListTile(
                  title: const Text('Notifications'),
                  subtitle: const Text('In-app agricultural & risk alerts'),
                  value: app.notificationsEnabled,
                  activeThumbColor: AppTheme.primary,
                  onChanged: (v) => app.setToggle('notifications', v),
                ),
                const Divider(height: 1),
                SwitchListTile(
                  title: const Text('GPS Location Access'),
                  subtitle: const Text('Allow attaching coordinates to scans and new olive trees'),
                  value: app.locationPermissionEnabled,
                  activeThumbColor: AppTheme.primary,
                  onChanged: (v) => app.setToggle('location', v),
                ),
                const Divider(height: 1),
                SwitchListTile(
                  title: const Text('Dark Theme'),
                  value: app.isDarkMode,
                  activeThumbColor: AppTheme.primary,
                  onChanged: (v) => app.setToggle('dark', v),
                ),
              ],
            ),
          ),

          const SizedBox(height: 12),

          Card(
            child: Padding(
              padding: const EdgeInsets.all(14),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      const Text('FastAPI Backend Connection', style: TextStyle(fontWeight: FontWeight.w800)),
                      StatusPill(
                        label: app.isBackendOnline ? 'Connected' : 'Offline Fallback',
                        color: app.isBackendOnline ? AppTheme.healthy : AppTheme.warning,
                      ),
                    ],
                  ),
                  const SizedBox(height: 10),
                  TextField(
                    controller: _urlCtrl,
                    decoration: const InputDecoration(
                      labelText: 'API Base URL',
                      hintText: 'http://10.0.2.2:8000/api',
                    ),
                  ),
                  const SizedBox(height: 10),
                  SizedBox(
                    width: double.infinity,
                    child: ElevatedButton.icon(
                      onPressed: () async {
                        await app.updateBackendUrl(_urlCtrl.text);
                        if (!context.mounted) return;
                        ScaffoldMessenger.of(context).showSnackBar(
                          SnackBar(
                            content: Text(
                              app.isBackendOnline
                                  ? 'Connected to FastAPI backend!'
                                  : 'Backend unreachable — continuing in Offline Demo Mode.',
                            ),
                          ),
                        );
                      },
                      icon: const Icon(Icons.sync_rounded),
                      label: const Text('Test & Save API Connection'),
                    ),
                  ),
                ],
              ),
            ),
          ),

          const SizedBox(height: 18),

          OutlinedButton.icon(
            onPressed: () async {
              await app.logout();
              if (!context.mounted) return;
              context.go('/login');
            },
            icon: const Icon(Icons.logout_rounded, color: AppTheme.critical),
            label: Text(loc.t('logout'), style: const TextStyle(color: AppTheme.critical)),
          ),
        ],
      ),
    );
  }
}
