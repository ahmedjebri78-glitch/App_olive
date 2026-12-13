import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:intl/intl.dart';
import 'package:provider/provider.dart';

import '../../core/localization/app_localizations.dart';
import '../../core/theme/app_theme.dart';
import '../../providers/app_provider.dart';
import '../../widgets/common/common_widgets.dart';

class ReportsScreen extends StatefulWidget {
  const ReportsScreen({super.key});

  @override
  State<ReportsScreen> createState() => _ReportsScreenState();
}

class _ReportsScreenState extends State<ReportsScreen> {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      context.read<AppProvider>().generateReport();
    });
  }

  @override
  Widget build(BuildContext context) {
    final loc = AppLocalizations.of(context);
    final app = context.watch<AppProvider>();
    final rep = app.latestReport;

    return Scaffold(
      appBar: AppBar(
        title: Text(loc.t('reports')),
        actions: [
          if (rep != null)
            IconButton(
              tooltip: 'Copy Report Markdown',
              onPressed: () async {
                await Clipboard.setData(ClipboardData(text: rep.markdownReport));
                if (!context.mounted) return;
                ScaffoldMessenger.of(context).showSnackBar(
                  const SnackBar(content: Text('Report copied to clipboard (PDF export hook ready).')),
                );
              },
              icon: const Icon(Icons.copy_all_rounded),
            ),
        ],
      ),
      body: rep == null
          ? const Center(child: CircularProgressIndicator(color: AppTheme.primary))
          : ListView(
              padding: const EdgeInsets.fromLTRB(16, 12, 16, 28),
              children: [
                DisclaimerBanner(text: rep.dataProvenanceNote, color: AppTheme.warning),
                const SizedBox(height: 12),
                Card(
                  child: Padding(
                    padding: const EdgeInsets.all(16),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          rep.farm.name,
                          style: const TextStyle(fontSize: 19, fontWeight: FontWeight.w800, color: AppTheme.primary),
                        ),
                        Text(
                          'Generated: ${DateFormat('dd/MM/yyyy HH:mm').format(rep.generatedAt)}',
                          style: const TextStyle(fontSize: 12, color: AppTheme.mutedText),
                        ),
                        const Divider(height: 22),
                        Text('Trees Analyzed (Scans): ${rep.treesAnalyzedCount}'),
                        Text(
                          'Environmental Snapshot (${rep.latestEnvironmentalConditions.isSimulated ? 'Simulated' : 'Live'}): '
                          '${rep.latestEnvironmentalConditions.temperatureC}°C, '
                          'RH ${rep.latestEnvironmentalConditions.humidityPct}%, '
                          'Soil ${rep.latestEnvironmentalConditions.soilMoisturePct}%',
                        ),
                        Text(
                          'Risk Estimate: ${rep.latestRiskAssessment.riskLevel} '
                          '(${rep.latestRiskAssessment.riskScore.toStringAsFixed(1)}/100)',
                        ),
                        Text('Drone Missions Logged: ${rep.droneInspectionsSummary.length}'),
                        Text('Recent Alerts: ${rep.recentAlerts.length}'),
                      ],
                    ),
                  ),
                ),
                const SizedBox(height: 14),
                const SectionHeader(title: 'Exportable Summary (Markdown / PDF-Ready)'),
                Card(
                  child: Padding(
                    padding: const EdgeInsets.all(14),
                    child: SelectableText(
                      rep.markdownReport,
                      style: const TextStyle(fontFamily: 'monospace', fontSize: 12.5, height: 1.45),
                    ),
                  ),
                ),
              ],
            ),
    );
  }
}
