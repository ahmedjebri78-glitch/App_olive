import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

import '../../core/localization/app_localizations.dart';
import '../../core/theme/app_theme.dart';
import '../../providers/app_provider.dart';
import '../../widgets/common/common_widgets.dart';

/// Hub tab for Farm Operations: Farm Map, Olive Trees, IoT Monitoring, Risk Prediction, and Drone Monitoring.
class FarmHubScreen extends StatelessWidget {
  const FarmHubScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final loc = AppLocalizations.of(context);
    final app = context.watch<AppProvider>();
    final dash = app.dashboard;

    return ListView(
      padding: const EdgeInsets.fromLTRB(16, 12, 16, 28),
      children: [
        if (dash != null)
          Card(
            color: AppTheme.lightGreen,
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Row(
                children: [
                  const CircleAvatar(
                    backgroundColor: AppTheme.primary,
                    child: Icon(Icons.agriculture_rounded, color: Colors.white),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          dash.farm.name,
                          style: const TextStyle(
                            fontWeight: FontWeight.w800,
                            fontSize: 16,
                            color: AppTheme.darkText,
                          ),
                        ),
                        Text(
                          '${dash.farm.region} • ${dash.farm.totalTrees} trees (${app.trees.length} GPS indexed)',
                          style: const TextStyle(fontSize: 12.5, color: AppTheme.mutedText),
                        ),
                      ],
                    ),
                  ),
                ],
              ),
            ),
          ),
        const SizedBox(height: 14),
        _ModuleTile(
          icon: Icons.map_rounded,
          title: loc.t('farm_map'),
          subtitle: 'Interactive OpenStreetMap with olive trees, ESP32 stations, and drone zones',
          accent: AppTheme.primary,
          onTap: () => context.push('/farm-map'),
        ),
        _ModuleTile(
          icon: Icons.sensors_rounded,
          title: loc.t('iot_monitoring'),
          subtitle: 'BME280, soil moisture, leaf wetness, rain gauge & scenario simulator',
          accent: AppTheme.info,
          onTap: () => context.push('/monitoring'),
        ),
        _ModuleTile(
          icon: Icons.analytics_rounded,
          title: loc.t('risk_prediction'),
          subtitle: 'Environmental disease suitability score & 5-day weather risk trend',
          accent: AppTheme.warning,
          onTap: () => context.push('/risk'),
        ),
        _ModuleTile(
          icon: Icons.flight_takeoff_rounded,
          title: loc.t('drone_monitoring'),
          subtitle: 'UAV mission history, aerial canopy analysis & approximate tree geolocation',
          accent: AppTheme.secondary,
          onTap: () => context.push('/drone'),
        ),
        _ModuleTile(
          icon: Icons.history_rounded,
          title: loc.t('history'),
          subtitle: 'Filterable log of leaf scans, drone flights, and risk evaluations',
          accent: AppTheme.darkText,
          onTap: () => context.push('/history'),
        ),
        const SizedBox(height: 14),
        SectionHeader(
          title: 'Indexed Olive Trees (${app.trees.length})',
          trailing: TextButton(
            onPressed: () => context.push('/farm-map'),
            child: const Text('+ Map / Add'),
          ),
        ),
        ...app.trees.map(
          (t) => Padding(
            padding: const EdgeInsets.only(bottom: 8),
            child: Card(
              child: ListTile(
                leading: CircleAvatar(
                  backgroundColor: statusColor(t.healthStatus).withValues(alpha: 0.14),
                  child: Icon(Icons.park_rounded, color: statusColor(t.healthStatus)),
                ),
                title: Text('${t.treeCode} • ${t.cultivar}',
                    style: const TextStyle(fontWeight: FontWeight.w700)),
                subtitle: Text(
                  t.latestDiagnosis,
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                  style: const TextStyle(fontSize: 12.5, color: AppTheme.mutedText),
                ),
                trailing: StatusPill(
                  label: t.healthStatus,
                  color: statusColor(t.healthStatus),
                ),
                onTap: () => context.push('/trees/${t.id}'),
              ),
            ),
          ),
        ),
      ],
    );
  }
}

class _ModuleTile extends StatelessWidget {
  final IconData icon;
  final String title;
  final String subtitle;
  final Color accent;
  final VoidCallback onTap;

  const _ModuleTile({
    required this.icon,
    required this.title,
    required this.subtitle,
    required this.accent,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 10),
      child: Card(
        child: ListTile(
          contentPadding: const EdgeInsets.symmetric(horizontal: 14, vertical: 6),
          leading: Container(
            padding: const EdgeInsets.all(10),
            decoration: BoxDecoration(
              color: accent.withValues(alpha: 0.14),
              borderRadius: BorderRadius.circular(12),
            ),
            child: Icon(icon, color: accent),
          ),
          title: Text(title, style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 15)),
          subtitle: Text(subtitle, style: const TextStyle(fontSize: 12.5, color: AppTheme.mutedText)),
          trailing: const Icon(Icons.chevron_right_rounded),
          onTap: onTap,
        ),
      ),
    );
  }
}
