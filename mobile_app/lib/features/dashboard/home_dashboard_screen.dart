import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:intl/intl.dart';
import 'package:provider/provider.dart';

import '../../core/localization/app_localizations.dart';
import '../../core/theme/app_theme.dart';
import '../../providers/app_provider.dart';
import '../../widgets/common/common_widgets.dart';

class HomeDashboardScreen extends StatelessWidget {
  const HomeDashboardScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final loc = AppLocalizations.of(context);
    final app = context.watch<AppProvider>();
    final dash = app.dashboard;

    if (dash == null) {
      return const Center(child: CircularProgressIndicator(color: AppTheme.primary));
    }

    final s = dash.latestSensors;
    final r = dash.riskOverview;
    final userName = app.currentUser?.fullName ?? 'Karim Ben Salah';
    final dateStr = DateFormat('EEE, d MMM yyyy', loc.code).format(DateTime.now());

    return RefreshIndicator(
      onRefresh: app.refreshAll,
      color: AppTheme.primary,
      child: ListView(
        padding: const EdgeInsets.fromLTRB(16, 12, 16, 28),
        children: [
          // A. Welcome Section
          Card(
            color: AppTheme.primary,
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      CircleAvatar(
                        radius: 22,
                        backgroundColor: AppTheme.lightGreen,
                        child: Text(
                          userName.isNotEmpty ? userName[0].toUpperCase() : 'O',
                          style: const TextStyle(
                            color: AppTheme.primary,
                            fontWeight: FontWeight.w800,
                            fontSize: 18,
                          ),
                        ),
                      ),
                      const SizedBox(width: 12),
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              userName,
                              style: const TextStyle(
                                color: Colors.white,
                                fontWeight: FontWeight.w800,
                                fontSize: 16.5,
                              ),
                            ),
                            Text(
                              '${dash.farm.name} • $dateStr',
                              style: TextStyle(
                                color: Colors.white.withValues(alpha: 0.85),
                                fontSize: 12,
                              ),
                            ),
                          ],
                        ),
                      ),
                      StatusPill(
                        label: dash.isSimulatedSensors ? loc.t('simulated_badge') : loc.t('live_badge'),
                        color: Colors.white,
                      ),
                    ],
                  ),
                ],
              ),
            ),
          ),

          const SizedBox(height: 14),

          // F. Quick Actions
          SectionHeader(title: loc.t('quick_actions')),
          Row(
            children: [
              Expanded(
                child: _QuickAction(
                  icon: Icons.document_scanner_rounded,
                  label: loc.t('scan_a_tree'),
                  onTap: () => context.go('/scan'),
                ),
              ),
              const SizedBox(width: 8),
              Expanded(
                child: _QuickAction(
                  icon: Icons.auto_awesome_rounded,
                  label: loc.t('ask_ai'),
                  onTap: () => context.go('/assistant'),
                ),
              ),
              const SizedBox(width: 8),
              Expanded(
                child: _QuickAction(
                  icon: Icons.map_rounded,
                  label: loc.t('view_farm_map'),
                  onTap: () => context.push('/farm-map'),
                ),
              ),
              const SizedBox(width: 8),
              Expanded(
                child: _QuickAction(
                  icon: Icons.sensors_rounded,
                  label: loc.t('view_monitoring'),
                  onTap: () => context.push('/monitoring'),
                ),
              ),
            ],
          ),

          const SizedBox(height: 18),

          // B. Farm Health Overview
          SectionHeader(
            title: loc.t('farm_health_overview'),
            trailing: StatusPill(
              label: '${dash.farm.healthStatus} (${dash.farm.healthScore}/100)',
              color: statusColor(dash.farm.healthStatus),
            ),
          ),
          GridView.count(
            crossAxisCount: 2,
            shrinkWrap: true,
            physics: const NeverScrollableScrollPhysics(),
            mainAxisSpacing: 10,
            crossAxisSpacing: 10,
            childAspectRatio: 1.5,
            children: [
              MetricTileCard(
                label: loc.t('monitored_trees'),
                value: '${dash.farm.totalTrees}',
                icon: Icons.park_rounded,
                accent: AppTheme.primary,
                subtitle: '${dash.farm.areaHectares} ha • ${app.trees.length} GPS',
              ),
              MetricTileCard(
                label: loc.t('healthy_trees'),
                value: '${dash.farm.healthyTreesCount}',
                icon: Icons.check_circle_outline_rounded,
                accent: AppTheme.healthy,
                subtitle: 'Indexed sample trees',
              ),
              MetricTileCard(
                label: loc.t('inspection_needed'),
                value: '${dash.farm.inspectionTreesCount}',
                icon: Icons.visibility_outlined,
                accent: AppTheme.warning,
                subtitle: 'Scout recommended',
              ),
              MetricTileCard(
                label: loc.t('suspected_disease'),
                value: '${dash.farm.suspectedDiseaseTreesCount}',
                icon: Icons.coronavirus_outlined,
                accent: AppTheme.critical,
                subtitle: 'Verify on-site',
              ),
            ],
          ),

          const SizedBox(height: 18),

          // C. Environmental Conditions
          SectionHeader(
            title: loc.t('env_conditions'),
            trailing: TextButton(
              onPressed: () => context.push('/monitoring'),
              child: Text(loc.t('view_monitoring')),
            ),
          ),
          GridView.count(
            crossAxisCount: 2,
            shrinkWrap: true,
            physics: const NeverScrollableScrollPhysics(),
            mainAxisSpacing: 10,
            crossAxisSpacing: 10,
            childAspectRatio: 1.48,
            children: [
              MetricTileCard(
                label: 'Air Temp',
                value: '${s.temperatureC.toStringAsFixed(1)} °C',
                icon: Icons.thermostat_rounded,
                accent: AppTheme.warning,
                subtitle: '${s.stationCode} • ${s.connectionStatus}',
              ),
              MetricTileCard(
                label: 'Humidity',
                value: '${s.humidityPct.toStringAsFixed(1)} %',
                icon: Icons.water_drop_rounded,
                accent: AppTheme.info,
                subtitle: DateFormat('HH:mm').format(s.timestamp),
              ),
              MetricTileCard(
                label: 'Soil Moisture',
                value: '${s.soilMoisturePct.toStringAsFixed(1)} %',
                icon: Icons.grass_rounded,
                accent: AppTheme.primary,
                subtitle: s.isSimulated ? 'Simulated' : 'Live',
              ),
              MetricTileCard(
                label: 'Rainfall',
                value: '${s.rainfallMm.toStringAsFixed(1)} mm',
                icon: Icons.grain_rounded,
                accent: AppTheme.secondary,
                subtitle: s.stationCode,
              ),
              MetricTileCard(
                label: 'Leaf Wetness',
                value: '${s.leafWetnessHours.toStringAsFixed(1)} h',
                icon: Icons.opacity_rounded,
                accent: AppTheme.secondary,
                subtitle: '${s.leafWetnessPct.toStringAsFixed(0)}% surface',
              ),
              MetricTileCard(
                label: 'Wind Speed',
                value: '${s.windSpeedKmh.toStringAsFixed(1)} km/h',
                icon: Icons.air_rounded,
                accent: AppTheme.info,
                subtitle: '${s.pressureHpa.toStringAsFixed(0)} hPa',
              ),
            ],
          ),

          const SizedBox(height: 18),

          // D. Disease Risk Overview
          SectionHeader(
            title: loc.t('disease_risk_overview'),
            trailing: TextButton(
              onPressed: () => context.push('/risk'),
              child: Text(loc.t('risk_prediction')),
            ),
          ),
          Card(
            child: Padding(
              padding: const EdgeInsets.all(14),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      Text(
                        '${r.riskScore.toStringAsFixed(0)} / 100',
                        style: const TextStyle(fontSize: 22, fontWeight: FontWeight.w800),
                      ),
                      StatusPill(label: r.riskLevel, color: statusColor(r.riskLevel)),
                    ],
                  ),
                  const SizedBox(height: 8),
                  Text(
                    'Disease Watch: ${r.diseaseCategoriesAtRisk.join(', ')}',
                    style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w600),
                  ),
                  const SizedBox(height: 6),
                  Text(
                    'Updated: ${DateFormat('dd/MM HH:mm').format(r.createdAt)} • ${r.scientificDisclaimer}',
                    style: const TextStyle(fontSize: 11.5, color: AppTheme.mutedText),
                  ),
                ],
              ),
            ),
          ),

          const SizedBox(height: 18),

          // E. Recent Activity
          SectionHeader(
            title: loc.t('recent_activity'),
            trailing: TextButton(
              onPressed: () => context.push('/history'),
              child: Text(loc.t('history')),
            ),
          ),
          ...dash.recentActivity.take(3).map(
                (item) => Padding(
                  padding: const EdgeInsets.only(bottom: 8),
                  child: Card(
                    child: ListTile(
                      leading: CircleAvatar(
                        backgroundColor: AppTheme.lightGreen,
                        child: Icon(
                          item.recordType == 'drone_analysis'
                              ? Icons.flight_rounded
                              : (item.recordType == 'risk_prediction'
                                  ? Icons.analytics_rounded
                                  : Icons.eco_rounded),
                          color: AppTheme.primary,
                        ),
                      ),
                      title: Text(item.title, style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 14)),
                      subtitle: Text(item.subtitle, style: const TextStyle(fontSize: 12, color: AppTheme.mutedText)),
                      trailing: StatusPill(label: item.statusBadge, color: statusColor(item.statusBadge)),
                      onTap: () => context.push('/history'),
                    ),
                  ),
                ),
              ),

          const SizedBox(height: 14),

          // G. Recent Alerts
          SectionHeader(
            title: loc.t('recent_alerts'),
            trailing: TextButton(
              onPressed: () => context.push('/notifications'),
              child: Text(loc.t('notifications')),
            ),
          ),
          ...dash.recentAlerts.take(3).map(
                (a) => Padding(
                  padding: const EdgeInsets.only(bottom: 8),
                  child: Card(
                    child: ListTile(
                      leading: Icon(Icons.warning_amber_rounded, color: statusColor(a.severity)),
                      title: Text(a.title, style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 13.5)),
                      subtitle: Text(a.description, maxLines: 2, overflow: TextOverflow.ellipsis, style: const TextStyle(fontSize: 12)),
                      trailing: StatusPill(label: a.severity, color: statusColor(a.severity)),
                      onTap: () => context.push('/notifications'),
                    ),
                  ),
                ),
              ),
        ],
      ),
    );
  }
}

class _QuickAction extends StatelessWidget {
  final IconData icon;
  final String label;
  final VoidCallback onTap;

  const _QuickAction({required this.icon, required this.label, required this.onTap});

  @override
  Widget build(BuildContext context) {
    return InkWell(
      borderRadius: BorderRadius.circular(14),
      onTap: onTap,
      child: Container(
        padding: const EdgeInsets.symmetric(vertical: 12, horizontal: 6),
        decoration: BoxDecoration(
          color: AppTheme.surfaceWhite,
          borderRadius: BorderRadius.circular(14),
          border: Border.all(color: AppTheme.cardBorder),
        ),
        child: Column(
          children: [
            Icon(icon, color: AppTheme.primary, size: 22),
            const SizedBox(height: 5),
            Text(
              label,
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
              textAlign: TextAlign.center,
              style: const TextStyle(fontSize: 11, fontWeight: FontWeight.w700, color: AppTheme.darkText),
            ),
          ],
        ),
      ),
    );
  }
}
