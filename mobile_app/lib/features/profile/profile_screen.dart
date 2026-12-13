import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

import '../../core/localization/app_localizations.dart';
import '../../core/theme/app_theme.dart';
import '../../providers/app_provider.dart';
import '../../widgets/common/common_widgets.dart';

class ProfileScreen extends StatelessWidget {
  const ProfileScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final loc = AppLocalizations.of(context);
    final app = context.watch<AppProvider>();
    final user = app.currentUser;

    return ListView(
      padding: const EdgeInsets.fromLTRB(16, 12, 16, 28),
      children: [
        Card(
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Row(
              children: [
                CircleAvatar(
                  radius: 30,
                  backgroundColor: AppTheme.lightGreen,
                  child: Text(
                    (user?.fullName ?? 'K')[0].toUpperCase(),
                    style: const TextStyle(fontSize: 24, fontWeight: FontWeight.w800, color: AppTheme.primary),
                  ),
                ),
                const SizedBox(width: 14),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        user?.fullName ?? 'Karim Ben Salah',
                        style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w800),
                      ),
                      Text(
                        user?.email ?? 'karim.oliveshield@demo.local',
                        style: const TextStyle(fontSize: 12.5, color: AppTheme.mutedText),
                      ),
                      const SizedBox(height: 6),
                      Text(
                        '${user?.farmName ?? 'Domaine El Zeitoun'} • ${user?.farmLocation ?? 'Sfax, Tunisia'}',
                        style: const TextStyle(fontSize: 12.5, fontWeight: FontWeight.w600, color: AppTheme.primary),
                      ),
                    ],
                  ),
                ),
                if (user?.isDemoUser ?? true)
                  StatusPill(label: loc.t('demo_mode_badge'), color: AppTheme.warning),
              ],
            ),
          ),
        ),

        const SizedBox(height: 14),

        _MenuTile(
          icon: Icons.summarize_outlined,
          title: loc.t('reports'),
          subtitle: 'Farm overview, disease counts, telemetry & exportable summary',
          onTap: () => context.push('/reports'),
        ),
        _MenuTile(
          icon: Icons.history_rounded,
          title: loc.t('history'),
          subtitle: 'All image diagnoses, drone flights, and risk assessments',
          onTap: () => context.push('/history'),
        ),
        _MenuTile(
          icon: Icons.notifications_outlined,
          title: loc.t('notifications'),
          subtitle: '${app.unreadAlertsCount} unread alerts',
          onTap: () => context.push('/notifications'),
        ),
        _MenuTile(
          icon: Icons.settings_outlined,
          title: loc.t('settings'),
          subtitle: 'Language (${app.locale.languageCode.toUpperCase()}), Demo Mode, API URL',
          onTap: () => context.push('/settings'),
        ),
      ],
    );
  }
}

class _MenuTile extends StatelessWidget {
  final IconData icon;
  final String title;
  final String subtitle;
  final VoidCallback onTap;

  const _MenuTile({
    required this.icon,
    required this.title,
    required this.subtitle,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 10),
      child: Card(
        child: ListTile(
          leading: CircleAvatar(
            backgroundColor: AppTheme.lightGreen,
            child: Icon(icon, color: AppTheme.primary),
          ),
          title: Text(title, style: const TextStyle(fontWeight: FontWeight.w700)),
          subtitle: Text(subtitle, style: const TextStyle(fontSize: 12.5, color: AppTheme.mutedText)),
          trailing: const Icon(Icons.chevron_right_rounded),
          onTap: onTap,
        ),
      ),
    );
  }
}
