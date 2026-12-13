import 'dart:typed_data';
import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:image_picker/image_picker.dart';
import 'package:provider/provider.dart';

import '../../core/localization/app_localizations.dart';
import '../../core/theme/app_theme.dart';
import '../../providers/app_provider.dart';
import '../../widgets/common/common_widgets.dart';

class ScanScreen extends StatefulWidget {
  final String? preselectedTreeId;

  const ScanScreen({super.key, this.preselectedTreeId});

  @override
  State<ScanScreen> createState() => _ScanScreenState();
}

class _ScanScreenState extends State<ScanScreen> {
  final ImagePicker _picker = ImagePicker();
  final TextEditingController _obsCtrl = TextEditingController();
  final TextEditingController _latCtrl = TextEditingController();
  final TextEditingController _lonCtrl = TextEditingController();

  String _plantPart = 'leaf';
  String? _selectedTreeId;
  bool _includeGps = false;
  Uint8List? _imageBytes;
  String? _imagePath;
  String? _imageName;
  bool _analyzing = false;

  @override
  void initState() {
    super.initState();
    _selectedTreeId = widget.preselectedTreeId;
  }

  @override
  void dispose() {
    _obsCtrl.dispose();
    _latCtrl.dispose();
    _lonCtrl.dispose();
    super.dispose();
  }

  Future<void> _pickImage(ImageSource source) async {
    try {
      final file = await _picker.pickImage(source: source, imageQuality: 85, maxWidth: 1600);
      if (file == null) return;
      final bytes = await file.readAsBytes();
      if (!mounted) return;
      setState(() {
        _imageBytes = bytes;
        _imagePath = file.path;
        _imageName = file.name;
      });
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Camera/Gallery unavailable on this device ($e). Use Demo Samples below.')),
      );
    }
  }

  Future<void> _runAnalysis({String? demoSampleKey}) async {
    final app = context.read<AppProvider>();
    setState(() => _analyzing = true);
    try {
      final lat = _includeGps ? double.tryParse(_latCtrl.text.trim()) : null;
      final lon = _includeGps ? double.tryParse(_lonCtrl.text.trim()) : null;
      final result = await app.analyzeTreeImage(
        plantPart: _plantPart,
        treeId: _selectedTreeId,
        latitude: lat,
        longitude: lon,
        farmerObservations: _obsCtrl.text.trim(),
        imagePath: _imagePath,
        imageBytes: _imageBytes,
        filename: _imageName,
        demoSampleKey: demoSampleKey,
      );
      if (!mounted) return;
      context.push('/diagnosis', extra: {'result': result, 'bytes': _imageBytes});
    } finally {
      if (mounted) setState(() => _analyzing = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final loc = AppLocalizations.of(context);
    final app = context.watch<AppProvider>();

    return ListView(
      padding: const EdgeInsets.fromLTRB(16, 12, 16, 28),
      children: [
        Text(
          loc.t('scan_a_tree'),
          style: const TextStyle(fontSize: 21, fontWeight: FontWeight.w800, color: AppTheme.darkText),
        ),
        const SizedBox(height: 8),

        // Image Quality Guidance Card
        Card(
          color: AppTheme.lightGreen,
          child: Padding(
            padding: const EdgeInsets.all(14),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  children: [
                    const Icon(Icons.tips_and_updates_outlined, color: AppTheme.primary, size: 19),
                    const SizedBox(width: 8),
                    Text(
                      loc.t('quality_guide'),
                      style: const TextStyle(fontWeight: FontWeight.w800, color: AppTheme.primary),
                    ),
                  ],
                ),
                const SizedBox(height: 6),
                const Text(
                  '• Use good natural lighting & avoid blurry shots\n'
                  '• Focus closely on the affected leaf, fruit, or branch\n'
                  '• Frame the whole leaf when possible; avoid distant clutter',
                  style: TextStyle(fontSize: 12.5, height: 1.4, color: AppTheme.darkText),
                ),
              ],
            ),
          ),
        ),

        const SizedBox(height: 14),

        // Acquisition + Preview
        Card(
          child: Padding(
            padding: const EdgeInsets.all(14),
            child: Column(
              children: [
                if (_imageBytes != null) ...[
                  ClipRRect(
                    borderRadius: BorderRadius.circular(14),
                    child: Image.memory(_imageBytes!, height: 210, width: double.infinity, fit: BoxFit.cover),
                  ),
                  const SizedBox(height: 10),
                  Row(
                    children: [
                      Expanded(
                        child: OutlinedButton.icon(
                          onPressed: _analyzing ? null : () => setState(() {
                            _imageBytes = null;
                            _imagePath = null;
                            _imageName = null;
                          }),
                          icon: const Icon(Icons.refresh_rounded),
                          label: Text(loc.t('retake')),
                        ),
                      ),
                      const SizedBox(width: 10),
                      Expanded(
                        child: ElevatedButton.icon(
                          onPressed: _analyzing ? null : () => _runAnalysis(),
                          icon: const Icon(Icons.auto_fix_high_rounded),
                          label: Text(loc.t('analyze_image')),
                        ),
                      ),
                    ],
                  ),
                ] else ...[
                  Row(
                    children: [
                      Expanded(
                        child: ElevatedButton.icon(
                          onPressed: _analyzing ? null : () => _pickImage(ImageSource.camera),
                          icon: const Icon(Icons.camera_alt_rounded),
                          label: Text(loc.t('take_photo')),
                        ),
                      ),
                      const SizedBox(width: 10),
                      Expanded(
                        child: OutlinedButton.icon(
                          onPressed: _analyzing ? null : () => _pickImage(ImageSource.gallery),
                          icon: const Icon(Icons.photo_library_outlined),
                          label: Text(loc.t('upload_gallery')),
                        ),
                      ),
                    ],
                  ),
                ],
                if (_analyzing) ...[
                  const SizedBox(height: 14),
                  const LinearProgressIndicator(color: AppTheme.primary),
                ],
              ],
            ),
          ),
        ),

        const SizedBox(height: 14),

        // Metadata Form
        Card(
          child: Padding(
            padding: const EdgeInsets.all(14),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const SectionHeader(title: 'Scan Metadata (Optional)'),
                SegmentedButton<String>(
                  segments: const [
                    ButtonSegment(value: 'leaf', label: Text('Leaf')),
                    ButtonSegment(value: 'fruit', label: Text('Fruit')),
                    ButtonSegment(value: 'branch', label: Text('Branch')),
                    ButtonSegment(value: 'other', label: Text('Other')),
                  ],
                  selected: {_plantPart},
                  onSelectionChanged: (s) => setState(() => _plantPart = s.first),
                ),
                const SizedBox(height: 12),
                DropdownButtonFormField<String?>(
                  initialValue: _selectedTreeId,
                  decoration: const InputDecoration(labelText: 'Olive Tree ID (Optional)'),
                  items: [
                    const DropdownMenuItem(value: null, child: Text('Unassigned / General parcel')),
                    ...app.trees.map(
                      (t) => DropdownMenuItem(value: t.id, child: Text('${t.treeCode} (${t.cultivar})')),
                    ),
                  ],
                  onChanged: (v) => setState(() => _selectedTreeId = v),
                ),
                const SizedBox(height: 10),
                SwitchListTile(
                  contentPadding: EdgeInsets.zero,
                  title: const Text('Attach GPS coordinates (with consent)', style: TextStyle(fontSize: 13.5)),
                  value: _includeGps,
                  activeThumbColor: AppTheme.primary,
                  onChanged: (v) {
                    setState(() {
                      _includeGps = v;
                      if (v && _latCtrl.text.isEmpty && app.dashboard != null) {
                        _latCtrl.text = app.dashboard!.farm.latitude.toStringAsFixed(5);
                        _lonCtrl.text = app.dashboard!.farm.longitude.toStringAsFixed(5);
                      }
                    });
                  },
                ),
                if (_includeGps)
                  Row(
                    children: [
                      Expanded(
                        child: TextField(
                          controller: _latCtrl,
                          keyboardType: TextInputType.number,
                          decoration: const InputDecoration(labelText: 'Latitude'),
                        ),
                      ),
                      const SizedBox(width: 8),
                      Expanded(
                        child: TextField(
                          controller: _lonCtrl,
                          keyboardType: TextInputType.number,
                          decoration: const InputDecoration(labelText: 'Longitude'),
                        ),
                      ),
                    ],
                  ),
                const SizedBox(height: 10),
                TextField(
                  controller: _obsCtrl,
                  maxLines: 2,
                  decoration: const InputDecoration(
                    labelText: 'Farmer observations',
                    hintText: 'e.g. Yellow halos on shaded lower leaves after rain',
                  ),
                ),
              ],
            ),
          ),
        ),

        const SizedBox(height: 14),

        // Demo Mode Presets
        Card(
          child: Padding(
            padding: const EdgeInsets.all(14),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                  children: [
                    const Text('Demo Mode Samples', style: TextStyle(fontWeight: FontWeight.w800, fontSize: 15)),
                    StatusPill(label: loc.t('demo_mode_badge'), color: AppTheme.warning),
                  ],
                ),
                const SizedBox(height: 10),
                Wrap(
                  spacing: 8,
                  runSpacing: 8,
                  children: [
                    _DemoChip('Peacock Spot', () => _runAnalysis(demoSampleKey: 'peacock_spot')),
                    _DemoChip('Anthracnose', () => _runAnalysis(demoSampleKey: 'anthracnose')),
                    _DemoChip('Cercosporiosis', () => _runAnalysis(demoSampleKey: 'cercosporiosis')),
                    _DemoChip('Olive Knot', () => _runAnalysis(demoSampleKey: 'olive_knot')),
                    _DemoChip('Healthy Leaf', () => _runAnalysis(demoSampleKey: 'healthy_leaf')),
                    _DemoChip('Other / Unknown', () => _runAnalysis(demoSampleKey: 'other_unknown')),
                  ],
                ),
              ],
            ),
          ),
        ),
      ],
    );
  }
}

class _DemoChip extends StatelessWidget {
  final String label;
  final VoidCallback onTap;
  const _DemoChip(this.label, this.onTap);

  @override
  Widget build(BuildContext context) {
    return ActionChip(
      avatar: const Icon(Icons.science_outlined, size: 16, color: AppTheme.primary),
      label: Text(label, style: const TextStyle(fontWeight: FontWeight.w600)),
      onPressed: onTap,
    );
  }
}
