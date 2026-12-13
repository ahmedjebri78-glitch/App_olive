import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';
import 'package:intl/intl.dart';
import 'package:provider/provider.dart';

import '../../core/localization/app_localizations.dart';
import '../../core/theme/app_theme.dart';
import '../../providers/app_provider.dart';
import '../../widgets/common/common_widgets.dart';

class DroneMonitoringScreen extends StatefulWidget {
  const DroneMonitoringScreen({super.key});

  @override
  State<DroneMonitoringScreen> createState() => _DroneMonitoringScreenState();
}

class _DroneMonitoringScreenState extends State<DroneMonitoringScreen> {
  final ImagePicker _picker = ImagePicker();
  bool _busy = false;

  Future<void> _uploadDronePhoto() async {
    final app = context.read<AppProvider>();
    setState(() => _busy = true);
    try {
      final picked = await _picker.pickImage(source: ImageSource.gallery, maxWidth: 1600);
      final bytes = picked != null ? await picked.readAsBytes() : null;
      final res = await app.analyzeDroneImage(imageBytes: bytes, filename: picked?.name);
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Analyzed ${res.filename}: ${res.geolocationPrecision}')),
      );
    } catch (_) {
      await app.analyzeDroneImage();
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final loc = AppLocalizations.of(context);
    final app = context.watch<AppProvider>();
    final drone = app.droneDashboard;

    return Scaffold(
      appBar: AppBar(title: Text(loc.t('drone_monitoring'))),
      body: drone == null
          ? const Center(child: CircularProgressIndicator(color: AppTheme.primary))
          : ListView(
              padding: const EdgeInsets.fromLTRB(16, 12, 16, 28),
              children: [
                Card(
                  color: AppTheme.primary,
                  child: Padding(
                    padding: const EdgeInsets.all(16),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Row(
                          mainAxisAlignment: MainAxisAlignment.spaceBetween,
                          children: [
                            Expanded(
                              child: Text(
                                drone.droneName,
                                style: const TextStyle(color: Colors.white, fontWeight: FontWeight.w800, fontSize: 17),
                              ),
                            ),
                            StatusPill(
                              label: drone.isSimulated ? 'Simulated UAV' : 'Connected',
                              color: Colors.white,
                            ),
                          ],
                        ),
                        const SizedBox(height: 6),
                        Text(
                          '${drone.connectionStatus} • Battery: ${drone.batteryPct}%',
                          style: TextStyle(color: Colors.white.withValues(alpha: 0.85), fontSize: 13),
                        ),
                        const SizedBox(height: 6),
                        Text(
                          'Last GPS: ${drone.lastLatitude.toStringAsFixed(5)}, ${drone.lastLongitude.toStringAsFixed(5)} • Status: ${drone.missionStatus}',
                          style: TextStyle(color: Colors.white.withValues(alpha: 0.85), fontSize: 12),
                        ),
                      ],
                    ),
                  ),
                ),

                const SizedBox(height: 12),

                GridView.count(
                  crossAxisCount: 2,
                  shrinkWrap: true,
                  physics: const NeverScrollableScrollPhysics(),
                  mainAxisSpacing: 10,
                  crossAxisSpacing: 10,
                  childAspectRatio: 1.6,
                  children: [
                    MetricTileCard(
                      label: 'Images Collected',
                      value: '${drone.totalImagesCollected}',
                      icon: Icons.photo_camera_back_rounded,
                      accent: AppTheme.info,
                    ),
                    MetricTileCard(
                      label: 'Suspicious Trees',
                      value: '${drone.totalSuspiciousTrees}',
                      icon: Icons.warning_amber_rounded,
                      accent: AppTheme.warning,
                    ),
                  ],
                ),

                const SizedBox(height: 12),
                DisclaimerBanner(
                  text: drone.architectureNote,
                  color: AppTheme.info,
                  icon: Icons.precision_manufacturing_outlined,
                ),
                const SizedBox(height: 12),

                Row(
                  children: [
                    Expanded(
                      child: ElevatedButton.icon(
                        onPressed: _busy
                            ? null
                            : () async {
                                setState(() => _busy = true);
                                await app.launchSimulatedDroneMission('North Grove Block A', 40.0);
                                if (mounted) setState(() => _busy = false);
                              },
                        icon: const Icon(Icons.flight_takeoff_rounded),
                        label: const Text('Simulate Mission'),
                      ),
                    ),
                    const SizedBox(width: 10),
                    Expanded(
                      child: OutlinedButton.icon(
                        onPressed: _busy ? null : _uploadDronePhoto,
                        icon: const Icon(Icons.upload_file_rounded),
                        label: const Text('Analyze UAV Image'),
                      ),
                    ),
                  ],
                ),

                const SizedBox(height: 18),
                const SectionHeader(title: 'Mission History'),
                ...drone.missions.map(
                  (m) => Padding(
                    padding: const EdgeInsets.only(bottom: 10),
                    child: Card(
                      child: ListTile(
                        leading: const CircleAvatar(
                          backgroundColor: AppTheme.lightGreen,
                          child: Icon(Icons.flight_rounded, color: AppTheme.primary),
                        ),
                        title: Text('${m.missionCode} • ${m.parcelName}',
                            style: const TextStyle(fontWeight: FontWeight.w700)),
                        subtitle: Text(
                          '${DateFormat('dd/MM HH:mm').format(m.startedAt)} • ${m.imagesCollected} imgs • '
                          '${m.treesAnalyzed} trees • ${m.suspiciousTreesCount} suspicious\n${m.summary}',
                          style: const TextStyle(fontSize: 12),
                        ),
                        trailing: StatusPill(
                          label: '${m.stressedCanopyPct.toStringAsFixed(1)}%',
                          color: statusColor(m.stressedCanopyPct > 14 ? 'High' : 'Moderate'),
                        ),
                      ),
                    ),
                  ),
                ),

                const SizedBox(height: 14),
                const SectionHeader(title: 'Georeferenced Drone Detections'),
                ...drone.recentImages.map(
                  (img) => Padding(
                    padding: const EdgeInsets.only(bottom: 8),
                    child: Card(
                      child: ListTile(
                        leading: const Icon(Icons.gps_fixed_rounded, color: AppTheme.warning),
                        title: Text(img.detectedIssue, style: const TextStyle(fontWeight: FontWeight.w700, fontSize: 13.5)),
                        subtitle: Text(
                          '${img.filename} • Est: ${img.estimatedTreeLat.toStringAsFixed(5)}, ${img.estimatedTreeLon.toStringAsFixed(5)}\n${img.geolocationPrecision}',
                          style: const TextStyle(fontSize: 11.5),
                        ),
                        trailing: StatusPill(
                          label: '${img.confidencePercent.toStringAsFixed(0)}%',
                          color: AppTheme.warning,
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
