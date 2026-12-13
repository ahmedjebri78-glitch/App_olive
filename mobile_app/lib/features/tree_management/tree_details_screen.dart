import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:intl/intl.dart';
import 'package:provider/provider.dart';

import '../../core/localization/app_localizations.dart';
import '../../core/theme/app_theme.dart';
import '../../models/farm_models.dart';
import '../../providers/app_provider.dart';
import '../../widgets/common/common_widgets.dart';

class TreeDetailsScreen extends StatefulWidget {
  final String treeId;

  const TreeDetailsScreen({super.key, required this.treeId});

  @override
  State<TreeDetailsScreen> createState() => _TreeDetailsScreenState();
}

class _TreeDetailsScreenState extends State<TreeDetailsScreen> {
  OliveTreeDetail? _detail;
  bool _loading = true;
  final TextEditingController _noteCtrl = TextEditingController();

  @override
  void initState() {
    super.initState();
    _load();
  }

  @override
  void dispose() {
    _noteCtrl.dispose();
    super.dispose();
  }

  Future<void> _load() async {
    final detail = await context.read<AppProvider>().farmService.fetchTreeDetail(widget.treeId);
    if (!mounted) return;
    setState(() {
      _detail = detail;
      _loading = false;
    });
  }

  Future<void> _addNote() async {
    final note = _noteCtrl.text.trim();
    if (note.isEmpty) return;
    _noteCtrl.clear();
    await context.read<AppProvider>().farmService.addTreeNote(widget.treeId, note);
    await _load();
  }

  @override
  Widget build(BuildContext context) {
    final loc = AppLocalizations.of(context);

    return Scaffold(
      appBar: AppBar(title: Text(loc.t('tree_details'))),
      body: _loading || _detail == null
          ? const Center(child: CircularProgressIndicator(color: AppTheme.primary))
          : ListView(
              padding: const EdgeInsets.fromLTRB(16, 12, 16, 28),
              children: [
                Card(
                  child: Padding(
                    padding: const EdgeInsets.all(16),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Row(
                          mainAxisAlignment: MainAxisAlignment.spaceBetween,
                          children: [
                            Text(
                              _detail!.tree.treeCode,
                              style: const TextStyle(fontSize: 22, fontWeight: FontWeight.w800, color: AppTheme.primary),
                            ),
                            StatusPill(
                              label: _detail!.tree.healthStatus,
                              color: statusColor(_detail!.tree.healthStatus),
                            ),
                          ],
                        ),
                        const SizedBox(height: 6),
                        Text('Farm: ${_detail!.farmName} (${_detail!.tree.farmId})'),
                        Text('Cultivar: ${_detail!.tree.cultivar} • Planted: ${_detail!.tree.plantingYear ?? 'N/A'}'),
                        Text(
                          'GPS: ${_detail!.tree.latitude.toStringAsFixed(5)}, ${_detail!.tree.longitude.toStringAsFixed(5)}',
                          style: const TextStyle(fontSize: 12.5, color: AppTheme.mutedText),
                        ),
                        const SizedBox(height: 8),
                        Text(
                          'Latest Diagnosis: ${_detail!.tree.latestDiagnosis}',
                          style: const TextStyle(fontWeight: FontWeight.w700),
                        ),
                        if (_detail!.tree.lastInspectionAt != null)
                          Text(
                            'Last Inspection: ${DateFormat('dd/MM/yyyy HH:mm').format(_detail!.tree.lastInspectionAt!)}',
                            style: const TextStyle(fontSize: 12, color: AppTheme.mutedText),
                          ),
                      ],
                    ),
                  ),
                ),

                const SizedBox(height: 12),
                ElevatedButton.icon(
                  onPressed: () => context.go('/scan?treeId=${_detail!.tree.id}'),
                  icon: const Icon(Icons.document_scanner_rounded),
                  label: Text(loc.t('scan_a_tree')),
                ),

                const SizedBox(height: 16),
                const SectionHeader(title: 'Environmental Context'),
                Card(
                  child: Padding(
                    padding: const EdgeInsets.all(14),
                    child: Text(
                      _detail!.environmentalContext.isEmpty
                          ? 'No station telemetry attached.'
                          : 'Temp: ${_detail!.environmentalContext['temperature_c']}°C • '
                              'Humidity: ${_detail!.environmentalContext['humidity_pct']}% • '
                              'Soil Moisture: ${_detail!.environmentalContext['soil_moisture_pct']}% • '
                              'Leaf Wetness: ${_detail!.environmentalContext['leaf_wetness_hours']}h '
                              '(${_detail!.environmentalContext['is_simulated'] == true ? 'Simulated' : 'Live'})',
                      style: const TextStyle(fontSize: 13.5),
                    ),
                  ),
                ),

                const SizedBox(height: 16),
                const SectionHeader(title: 'Diagnosis & Monitoring History'),
                if (_detail!.analyses.isEmpty)
                  const Card(
                    child: Padding(
                      padding: EdgeInsets.all(14),
                      child: Text('No image analyses recorded for this tree yet.'),
                    ),
                  )
                else
                  ..._detail!.analyses.map(
                    (a) => Padding(
                      padding: const EdgeInsets.only(bottom: 8),
                      child: Card(
                        child: ListTile(
                          leading: const Icon(Icons.eco_rounded, color: AppTheme.primary),
                          title: Text('${a['predicted_class']} (${a['plant_part']})',
                              style: const TextStyle(fontWeight: FontWeight.w700)),
                          subtitle: Text(
                            'Confidence: ${(a['confidence_percent'] as num).toStringAsFixed(1)}% • '
                            'Severity: ${a['estimated_severity']}',
                          ),
                        ),
                      ),
                    ),
                  ),

                const SizedBox(height: 16),
                const SectionHeader(title: 'Farmer Notes & Observations'),
                Card(
                  child: Padding(
                    padding: const EdgeInsets.all(14),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          _detail!.tree.notes.isEmpty ? 'No notes recorded yet.' : _detail!.tree.notes,
                          style: const TextStyle(fontSize: 13.5, height: 1.4),
                        ),
                        const SizedBox(height: 12),
                        Row(
                          children: [
                            Expanded(
                              child: TextField(
                                controller: _noteCtrl,
                                decoration: const InputDecoration(
                                  hintText: 'Add manual observation...',
                                ),
                              ),
                            ),
                            const SizedBox(width: 8),
                            ElevatedButton(onPressed: _addNote, child: const Text('Add')),
                          ],
                        ),
                      ],
                    ),
                  ),
                ),
              ],
            ),
    );
  }
}
