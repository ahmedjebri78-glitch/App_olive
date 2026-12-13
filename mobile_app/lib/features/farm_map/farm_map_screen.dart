import 'package:flutter/material.dart';
import 'package:flutter_map/flutter_map.dart';
import 'package:go_router/go_router.dart';
import 'package:latlong2/latlong.dart';
import 'package:provider/provider.dart';

import '../../core/localization/app_localizations.dart';
import '../../core/theme/app_theme.dart';
import '../../models/farm_models.dart';
import '../../providers/app_provider.dart';
import '../../widgets/common/common_widgets.dart';

class FarmMapScreen extends StatelessWidget {
  const FarmMapScreen({super.key});

  void _showTreeSheet(BuildContext context, OliveTreeSummary tree) {
    showModalBottomSheet(
      context: context,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(22)),
      ),
      builder: (_) => Padding(
        padding: const EdgeInsets.all(20),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Text(
                  '${tree.treeCode} • ${tree.cultivar}',
                  style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w800),
                ),
                StatusPill(label: tree.healthStatus, color: statusColor(tree.healthStatus)),
              ],
            ),
            const SizedBox(height: 8),
            Text('GPS: ${tree.latitude.toStringAsFixed(5)}, ${tree.longitude.toStringAsFixed(5)}'),
            const SizedBox(height: 6),
            Text('Latest Diagnosis: ${tree.latestDiagnosis}', style: const TextStyle(fontWeight: FontWeight.w600)),
            if (tree.notes.isNotEmpty) ...[
              const SizedBox(height: 6),
              Text(tree.notes, style: const TextStyle(color: AppTheme.mutedText, fontSize: 13)),
            ],
            const SizedBox(height: 16),
            SizedBox(
              width: double.infinity,
              child: ElevatedButton.icon(
                onPressed: () {
                  Navigator.pop(context);
                  context.push('/trees/${tree.id}');
                },
                icon: const Icon(Icons.open_in_new_rounded),
                label: const Text('View Tree Details'),
              ),
            ),
          ],
        ),
      ),
    );
  }

  void _showAddTreeDialog(BuildContext context, AppProvider app, FarmSummary farm) {
    final codeCtrl = TextEditingController();
    final cultivarCtrl = TextEditingController(text: 'Chemlali');
    final latCtrl = TextEditingController(text: (farm.latitude + 0.0007).toStringAsFixed(5));
    final lonCtrl = TextEditingController(text: (farm.longitude + 0.0005).toStringAsFixed(5));
    final notesCtrl = TextEditingController();

    showDialog(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Register Olive Tree'),
        content: SingleChildScrollView(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              TextField(
                controller: codeCtrl,
                decoration: const InputDecoration(labelText: 'Tree ID (e.g. OL-010)'),
              ),
              const SizedBox(height: 8),
              TextField(
                controller: cultivarCtrl,
                decoration: const InputDecoration(labelText: 'Cultivar'),
              ),
              const SizedBox(height: 8),
              TextField(
                controller: latCtrl,
                keyboardType: TextInputType.number,
                decoration: const InputDecoration(labelText: 'Latitude (manual or demo)'),
              ),
              const SizedBox(height: 8),
              TextField(
                controller: lonCtrl,
                keyboardType: TextInputType.number,
                decoration: const InputDecoration(labelText: 'Longitude'),
              ),
              const SizedBox(height: 8),
              TextField(
                controller: notesCtrl,
                decoration: const InputDecoration(labelText: 'Initial notes'),
              ),
            ],
          ),
        ),
        actions: [
          TextButton(onPressed: () => Navigator.pop(ctx), child: const Text('Cancel')),
          ElevatedButton(
            onPressed: () async {
              final lat = double.tryParse(latCtrl.text.trim()) ?? farm.latitude;
              final lon = double.tryParse(lonCtrl.text.trim()) ?? farm.longitude;
              await app.registerTree(
                treeCode: codeCtrl.text.trim(),
                latitude: lat,
                longitude: lon,
                cultivar: cultivarCtrl.text.trim(),
                healthStatus: 'Healthy',
                notes: notesCtrl.text.trim(),
              );
              if (ctx.mounted) Navigator.pop(ctx);
            },
            child: const Text('Register'),
          ),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final loc = AppLocalizations.of(context);
    final app = context.watch<AppProvider>();
    final mapData = app.farmMap;

    return Scaffold(
      appBar: AppBar(
        title: Text(loc.t('farm_map')),
        actions: [
          if (mapData != null)
            IconButton(
              tooltip: 'Register Tree',
              onPressed: () => _showAddTreeDialog(context, app, mapData.farm),
              icon: const Icon(Icons.add_location_alt_outlined),
            ),
        ],
      ),
      body: mapData == null
          ? const Center(child: CircularProgressIndicator(color: AppTheme.primary))
          : ListView(
              padding: const EdgeInsets.fromLTRB(16, 12, 16, 28),
              children: [
                if (mapData.isSimulated)
                  const Padding(
                    padding: EdgeInsets.only(bottom: 10),
                    child: DisclaimerBanner(
                      text: 'Demo Farm Coordinates: Simulated parcel boundaries, stations, and approximate UAV markers.',
                      color: AppTheme.warning,
                    ),
                  ),
                Card(
                  clipBehavior: Clip.antiAlias,
                  child: SizedBox(
                    height: 320,
                    child: FlutterMap(
                      options: MapOptions(
                        initialCenter: LatLng(mapData.farm.latitude, mapData.farm.longitude),
                        initialZoom: 15.5,
                      ),
                      children: [
                        TileLayer(
                          urlTemplate: 'https://tile.openstreetmap.org/{z}/{x}/{y}.png',
                          userAgentPackageName: 'com.oliveshield.ai',
                        ),
                        if (mapData.farm.boundaryPolygon.length >= 3)
                          PolygonLayer(
                            polygons: [
                              Polygon(
                                points: mapData.farm.boundaryPolygon
                                    .map((pt) => LatLng(pt[0], pt[1]))
                                    .toList(),
                                color: AppTheme.secondary.withValues(alpha: 0.14),
                                borderColor: AppTheme.primary,
                                borderStrokeWidth: 2,
                              ),
                            ],
                          ),
                        MarkerLayer(
                          markers: [
                            // Olive Trees
                            ...mapData.trees.map(
                              (tree) => Marker(
                                point: LatLng(tree.latitude, tree.longitude),
                                width: 42,
                                height: 42,
                                child: GestureDetector(
                                  onTap: () => _showTreeSheet(context, tree),
                                  child: Container(
                                    decoration: BoxDecoration(
                                      color: statusColor(tree.healthStatus),
                                      shape: BoxShape.circle,
                                      border: Border.all(color: Colors.white, width: 2),
                                    ),
                                    child: const Icon(Icons.park_rounded, color: Colors.white, size: 20),
                                  ),
                                ),
                              ),
                            ),
                            // Smart Stations
                            ...mapData.stations.map(
                              (st) => Marker(
                                point: LatLng(st.latitude, st.longitude),
                                width: 38,
                                height: 38,
                                child: Container(
                                  decoration: BoxDecoration(
                                    color: AppTheme.info,
                                    borderRadius: BorderRadius.circular(10),
                                    border: Border.all(color: Colors.white, width: 2),
                                  ),
                                  child: const Icon(Icons.sensors_rounded, color: Colors.white, size: 18),
                                ),
                              ),
                            ),
                            // Approximate Drone Detections
                            ...mapData.droneZones.map(
                              (dz) => Marker(
                                point: LatLng(
                                  (dz['latitude'] as num).toDouble(),
                                  (dz['longitude'] as num).toDouble(),
                                ),
                                width: 34,
                                height: 34,
                                child: Container(
                                  decoration: BoxDecoration(
                                    color: AppTheme.warning,
                                    shape: BoxShape.circle,
                                    border: Border.all(color: Colors.white, width: 2),
                                  ),
                                  child: const Icon(Icons.flight_rounded, color: Colors.white, size: 17),
                                ),
                              ),
                            ),
                          ],
                        ),
                      ],
                    ),
                  ),
                ),

                const SizedBox(height: 12),
                Wrap(
                  spacing: 8,
                  runSpacing: 6,
                  children: const [
                    StatusPill(label: 'Healthy Tree', color: AppTheme.healthy, icon: Icons.park_rounded),
                    StatusPill(label: 'Needs Inspection', color: AppTheme.warning, icon: Icons.park_rounded),
                    StatusPill(label: 'Suspected Disease', color: AppTheme.critical, icon: Icons.park_rounded),
                    StatusPill(label: 'Smart Station', color: AppTheme.info, icon: Icons.sensors_rounded),
                  ],
                ),

                const SizedBox(height: 16),
                const SectionHeader(title: 'Managed Farms'),
                ...app.farms.map(
                  (f) => Padding(
                    padding: const EdgeInsets.only(bottom: 8),
                    child: Card(
                      child: ListTile(
                        title: Text(f.name, style: const TextStyle(fontWeight: FontWeight.w700)),
                        subtitle: Text('${f.region} • ${f.totalTrees} trees • ${f.cultivar}'),
                        trailing: f.farmId == app.selectedFarmId
                            ? const StatusPill(label: 'Active', color: AppTheme.primary)
                            : TextButton(
                                onPressed: () => app.selectFarm(f.farmId),
                                child: const Text('Select'),
                              ),
                      ),
                    ),
                  ),
                ),
              ],
            ),
    );
  }
}
