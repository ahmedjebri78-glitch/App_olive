import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import 'package:provider/provider.dart';

import '../../core/localization/app_localizations.dart';
import '../../core/theme/app_theme.dart';
import '../../models/alert_history_models.dart';
import '../../providers/app_provider.dart';
import '../../widgets/common/common_widgets.dart';

class HistoryScreen extends StatefulWidget {
  const HistoryScreen({super.key});

  @override
  State<HistoryScreen> createState() => _HistoryScreenState();
}

class _HistoryScreenState extends State<HistoryScreen> {
  String _typeFilter = 'all';
  String _search = '';

  void _openRecordDialog(BuildContext context, HistoryRecord item) {
    showDialog(
      context: context,
      builder: (_) => AlertDialog(
        title: Text(item.title),
        content: SingleChildScrollView(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            mainAxisSize: MainAxisSize.min,
            children: [
              Text('Date: ${DateFormat('dd/MM/yyyy HH:mm').format(item.createdAt)}'),
              Text('Type: ${item.recordType}'),
              if (item.treeCode != null) Text('Tree: ${item.treeCode}'),
              if (item.confidencePercent != null)
                Text('Model Confidence: ${item.confidencePercent!.toStringAsFixed(1)}%'),
              if (item.estimatedSeverity != null) Text('Estimated Severity: ${item.estimatedSeverity}'),
              const SizedBox(height: 10),
              Text(item.subtitle, style: const TextStyle(color: AppTheme.mutedText)),
              if (item.details['recommendations'] is List) ...[
                const SizedBox(height: 10),
                const Text('Recommendations:', style: TextStyle(fontWeight: FontWeight.w700)),
                ...(item.details['recommendations'] as List).map((r) => Text('• $r')),
              ],
            ],
          ),
        ),
        actions: [
          TextButton(onPressed: () => Navigator.pop(context), child: const Text('Close')),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final loc = AppLocalizations.of(context);
    final app = context.watch<AppProvider>();

    final filtered = app.history.where((h) {
      if (_typeFilter != 'all' && h.recordType != _typeFilter) return false;
      if (_search.isNotEmpty) {
        final q = _search.toLowerCase();
        return h.title.toLowerCase().contains(q) ||
            (h.diseaseName ?? '').toLowerCase().contains(q) ||
            (h.treeCode ?? '').toLowerCase().contains(q);
      }
      return true;
    }).toList();

    return Scaffold(
      appBar: AppBar(title: Text(loc.t('history'))),
      body: Column(
        children: [
          Padding(
            padding: const EdgeInsets.fromLTRB(16, 10, 16, 8),
            child: TextField(
              decoration: const InputDecoration(
                prefixIcon: Icon(Icons.search_rounded),
                hintText: 'Filter by disease or tree ID (e.g. OL-001)...',
              ),
              onChanged: (v) => setState(() => _search = v.trim()),
            ),
          ),
          SingleChildScrollView(
            scrollDirection: Axis.horizontal,
            padding: const EdgeInsets.symmetric(horizontal: 16),
            child: Row(
              children: [
                _filterChip('all', 'All'),
                _filterChip('leaf_scan', 'Image Scans'),
                _filterChip('drone_analysis', 'Drone Missions'),
                _filterChip('risk_prediction', 'Risk Assessments'),
              ],
            ),
          ),
          const SizedBox(height: 8),
          Expanded(
            child: filtered.isEmpty
                ? const EmptyStateView(
                    icon: Icons.history_rounded,
                    title: 'No matching analyses',
                    subtitle: 'Adjust filters or run a new olive tree scan.',
                  )
                : ListView.builder(
                    padding: const EdgeInsets.fromLTRB(16, 4, 16, 24),
                    itemCount: filtered.length,
                    itemBuilder: (context, idx) {
                      final item = filtered[idx];
                      return Padding(
                        padding: const EdgeInsets.only(bottom: 10),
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
                            title: Text(item.title, style: const TextStyle(fontWeight: FontWeight.w700)),
                            subtitle: Text(
                              '${DateFormat('dd/MM HH:mm').format(item.createdAt)} • ${item.subtitle}',
                              style: const TextStyle(fontSize: 12),
                            ),
                            trailing: StatusPill(
                              label: item.statusBadge,
                              color: statusColor(item.statusBadge),
                            ),
                            onTap: () => _openRecordDialog(context, item),
                          ),
                        ),
                      );
                    },
                  ),
          ),
        ],
      ),
    );
  }

  Widget _filterChip(String key, String label) {
    return Padding(
      padding: const EdgeInsets.only(right: 8),
      child: ChoiceChip(
        label: Text(label),
        selected: _typeFilter == key,
        selectedColor: AppTheme.lightGreen,
        onSelected: (_) => setState(() => _typeFilter = key),
      ),
    );
  }
}
