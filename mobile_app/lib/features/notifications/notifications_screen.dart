import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import 'package:provider/provider.dart';

import '../../core/localization/app_localizations.dart';
import '../../core/theme/app_theme.dart';
import '../../providers/app_provider.dart';
import '../../widgets/common/common_widgets.dart';

class NotificationsScreen extends StatelessWidget {
  const NotificationsScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final loc = AppLocalizations.of(context);
    final app = context.watch<AppProvider>();

    return Scaffold(
      appBar: AppBar(title: Text(loc.t('notifications'))),
      body: app.alerts.isEmpty
          ? const EmptyStateView(
              icon: Icons.notifications_none_rounded,
              title: 'No alerts yet',
              subtitle: 'Environmental, sensor, drone, and AI disease alerts appear here.',
            )
          : ListView.builder(
              padding: const EdgeInsets.fromLTRB(16, 12, 16, 24),
              itemCount: app.alerts.length,
              itemBuilder: (context, idx) {
                final a = app.alerts[idx];
                return Padding(
                  padding: const EdgeInsets.only(bottom: 10),
                  child: Card(
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(18),
                      side: BorderSide(
                        color: a.isRead ? AppTheme.cardBorder : statusColor(a.severity),
                        width: a.isRead ? 1 : 1.5,
                      ),
                    ),
                    child: Padding(
                      padding: const EdgeInsets.all(14),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Row(
                            children: [
                              Icon(Icons.notifications_active_outlined, color: statusColor(a.severity)),
                              const SizedBox(width: 8),
                              Expanded(
                                child: Text(
                                  a.title,
                                  style: const TextStyle(fontWeight: FontWeight.w800, fontSize: 14.5),
                                ),
                              ),
                              StatusPill(label: a.severity, color: statusColor(a.severity)),
                            ],
                          ),
                          const SizedBox(height: 6),
                          Text(a.description, style: const TextStyle(fontSize: 13)),
                          const SizedBox(height: 6),
                          Text(
                            'Next action: ${a.recommendedAction}',
                            style: const TextStyle(fontSize: 12.5, fontWeight: FontWeight.w600, color: AppTheme.primary),
                          ),
                          const SizedBox(height: 8),
                          Row(
                            mainAxisAlignment: MainAxisAlignment.spaceBetween,
                            children: [
                              Text(
                                '${DateFormat('dd/MM HH:mm').format(a.createdAt)} • ${a.category}'
                                '${a.isSimulated ? ' • Demo/Sim' : ''}',
                                style: const TextStyle(fontSize: 11, color: AppTheme.mutedText),
                              ),
                              if (!a.isRead)
                                TextButton(
                                  onPressed: () => app.markAlertRead(a.alertId),
                                  child: const Text('Mark read'),
                                ),
                            ],
                          ),
                        ],
                      ),
                    ),
                  ),
                );
              },
            ),
    );
  }
}
