import 'dart:typed_data';
import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:intl/intl.dart';
import 'package:provider/provider.dart';

import '../../core/localization/app_localizations.dart';
import '../../core/theme/app_theme.dart';
import '../../models/disease_models.dart';
import '../../providers/app_provider.dart';
import '../../widgets/cards/affected_area_overlay.dart';
import '../../widgets/common/common_widgets.dart';

class DiagnosisDetailsScreen extends StatefulWidget {
  final DiseaseAnalysisResult result;
  final Uint8List? imageBytes;

  const DiagnosisDetailsScreen({
    super.key,
    required this.result,
    this.imageBytes,
  });

  @override
  State<DiagnosisDetailsScreen> createState() => _DiagnosisDetailsScreenState();
}

class _DiagnosisDetailsScreenState extends State<DiagnosisDetailsScreen> {
  bool _showOverlay = true;
  bool _savedFeedback = false;

  @override
  Widget build(BuildContext context) {
    final loc = AppLocalizations.of(context);
    final r = widget.result;

    return Scaffold(
      appBar: AppBar(
        title: const Text('Diagnosis Details'),
        actions: [
          if (r.isDemoMode)
            Padding(
              padding: const EdgeInsets.only(right: 12),
              child: StatusPill(label: loc.t('demo_mode_badge'), color: AppTheme.warning),
            ),
        ],
      ),
      body: ListView(
        padding: const EdgeInsets.fromLTRB(16, 12, 16, 28),
        children: [
          Card(
            child: Padding(
              padding: const EdgeInsets.all(14),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      const Text('Image & Highlighted Regions',
                          style: TextStyle(fontWeight: FontWeight.w700, fontSize: 15)),
                      if (r.explainabilityAvailable)
                        Switch(
                          value: _showOverlay,
                          activeThumbColor: AppTheme.primary,
                          onChanged: (v) => setState(() => _showOverlay = v),
                        ),
                    ],
                  ),
                  const SizedBox(height: 8),
                  AffectedAreaOverlay(
                    imageBytes: widget.imageBytes,
                    plantPart: r.plantPart,
                    regions: r.affectedRegions,
                    showOverlay: _showOverlay && r.explainabilityAvailable,
                  ),
                  const SizedBox(height: 8),
                  Text(
                    'Date: ${DateFormat('dd/MM/yyyy HH:mm').format(r.createdAt)} • Model: ${r.modelVersion}'
                    '${r.treeCode != null ? ' • Tree: ${r.treeCode}' : ''}'
                    '${r.latitude != null ? ' • GPS: ${r.latitude!.toStringAsFixed(4)}, ${r.longitude!.toStringAsFixed(4)}' : ''}',
                    style: const TextStyle(fontSize: 12, color: AppTheme.mutedText),
                  ),
                ],
              ),
            ),
          ),

          const SizedBox(height: 14),

          if (r.uncertaintyWarning != null) ...[
            DisclaimerBanner(
              text: r.uncertaintyWarning!,
              color: AppTheme.critical,
              icon: Icons.help_outline_rounded,
            ),
            const SizedBox(height: 12),
          ],

          Card(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    r.predictedDisease,
                    style: const TextStyle(fontSize: 22, fontWeight: FontWeight.w800, color: AppTheme.primary),
                  ),
                  Text(
                    r.scientificName,
                    style: const TextStyle(fontSize: 13.5, fontStyle: FontStyle.italic, color: AppTheme.mutedText),
                  ),
                  const SizedBox(height: 14),
                  Row(
                    children: [
                      Expanded(
                        child: Container(
                          padding: const EdgeInsets.all(12),
                          decoration: BoxDecoration(
                            color: AppTheme.lightGreen,
                            borderRadius: BorderRadius.circular(14),
                          ),
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text(loc.t('confidence_label'),
                                  style: const TextStyle(fontSize: 12, color: AppTheme.mutedText)),
                              const SizedBox(height: 4),
                              Text(
                                '${r.confidencePercent.toStringAsFixed(1)}%',
                                style: const TextStyle(
                                    fontSize: 22, fontWeight: FontWeight.w800, color: AppTheme.primary),
                              ),
                            ],
                          ),
                        ),
                      ),
                      const SizedBox(width: 10),
                      Expanded(
                        child: Container(
                          padding: const EdgeInsets.all(12),
                          decoration: BoxDecoration(
                            color: AppTheme.background,
                            borderRadius: BorderRadius.circular(14),
                            border: Border.all(color: AppTheme.cardBorder),
                          ),
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text(loc.t('severity_label'),
                                  style: const TextStyle(fontSize: 12, color: AppTheme.mutedText)),
                              const SizedBox(height: 4),
                              Text(
                                r.estimatedSeverity == 'Not estimated'
                                    ? loc.t('not_estimated')
                                    : r.estimatedSeverity,
                                style: const TextStyle(
                                    fontSize: 16, fontWeight: FontWeight.w800, color: AppTheme.darkText),
                              ),
                            ],
                          ),
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 12),
                  DisclaimerBanner(text: r.confidenceNote),
                  const SizedBox(height: 12),
                  Text(r.description, style: const TextStyle(fontSize: 14, height: 1.45)),
                ],
              ),
            ),
          ),

          const SizedBox(height: 12),

          _BulletCard(title: 'Possible Symptoms', icon: Icons.check_circle_outline, items: r.symptoms),
          const SizedBox(height: 12),
          _BulletCard(title: 'Possible Causes', icon: Icons.biotech_outlined, items: r.possibleCauses),
          const SizedBox(height: 12),
          _BulletCard(
              title: 'Associated Environmental Factors',
              icon: Icons.thermostat_outlined,
              items: r.environmentalFactors),
          const SizedBox(height: 12),
          _BulletCard(
              title: 'Preventive Recommendations',
              icon: Icons.shield_outlined,
              items: r.preventiveActions),

          const SizedBox(height: 16),

          Row(
            children: [
              Expanded(
                child: OutlinedButton.icon(
                  onPressed: () {
                    setState(() => _savedFeedback = true);
                    ScaffoldMessenger.of(context).showSnackBar(
                      const SnackBar(content: Text('Analysis saved to Farm History.')),
                    );
                  },
                  icon: Icon(_savedFeedback ? Icons.check_rounded : Icons.bookmark_border_rounded),
                  label: Text(loc.t('save_analysis')),
                ),
              ),
            ],
          ),
          const SizedBox(height: 10),
          ElevatedButton.icon(
            onPressed: () {
              final q = 'Why did my olive sample receive a ${r.predictedDisease} prediction '
                  '(${r.confidencePercent.toStringAsFixed(1)}% confidence) and what should I inspect next?';
              context.read<AppProvider>().sendChatMessage(q);
              context.go('/assistant');
            },
            icon: const Icon(Icons.auto_awesome_rounded),
            label: Text(loc.t('ask_about_result')),
          ),
        ],
      ),
    );
  }
}

class _BulletCard extends StatelessWidget {
  final String title;
  final IconData icon;
  final List<String> items;

  const _BulletCard({required this.title, required this.icon, required this.items});

  @override
  Widget build(BuildContext context) {
    if (items.isEmpty) return const SizedBox.shrink();
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(14),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            SectionHeader(title: title),
            ...items.map(
              (item) => Padding(
                padding: const EdgeInsets.only(bottom: 7),
                child: Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Icon(icon, size: 17, color: AppTheme.secondary),
                    const SizedBox(width: 8),
                    Expanded(child: Text(item, style: const TextStyle(fontSize: 13.5))),
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
