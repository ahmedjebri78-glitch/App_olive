import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import 'package:provider/provider.dart';

import '../../core/localization/app_localizations.dart';
import '../../core/theme/app_theme.dart';
import '../../providers/app_provider.dart';
import '../../widgets/charts/sensor_chart_widget.dart';
import '../../widgets/common/common_widgets.dart';

class MonitoringScreen extends StatefulWidget {
  const MonitoringScreen({super.key});

  @override
  State<MonitoringScreen> createState() => _MonitoringScreenState();
}

class _MonitoringScreenState extends State<MonitoringScreen> {
  String _selectedMetric = 'temperature';

  static const _scenarios = [
    ('normal', 'Normal'),
    ('high_humidity', 'High Humidity'),
    ('rainy', 'Rainy'),
    ('low_soil_moisture', 'Low Soil Moisture'),
    ('high_temperature', 'High Temp'),
    ('long_leaf_wetness', 'Long Wetness'),
  ];

  @override
  Widget build(BuildContext context) {
    final loc = AppLocalizations.of(context);
    final app = context.watch<AppProvider>();
    final data = app.sensors;

    return Scaffold(
      appBar: AppBar(title: Text(loc.t('iot_monitoring'))),
      body: data == null
          ? const Center(child: CircularProgressIndicator(color: AppTheme.primary))
          : RefreshIndicator(
              onRefresh: app.refreshAll,
              child: ListView(
                padding: const EdgeInsets.fromLTRB(16, 12, 16, 28),
                children: [
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      StatusPill(
                        label: data.isSimulated ? 'Simulated ESP32 Telemetry' : 'Live ESP32 Telemetry',
                        color: data.isSimulated ? AppTheme.warning : AppTheme.healthy,
                        icon: Icons.sensors_rounded,
                      ),
                      Text(
                        'Scenario: ${data.activeScenario}',
                        style: const TextStyle(fontSize: 12, color: AppTheme.mutedText, fontWeight: FontWeight.w600),
                      ),
                    ],
                  ),
                  const SizedBox(height: 10),

                  // Configurable Simulation Scenarios
                  Card(
                    child: Padding(
                      padding: const EdgeInsets.all(14),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          const SectionHeader(title: 'ESP32 Sensor Simulator Scenarios'),
                          Wrap(
                            spacing: 8,
                            runSpacing: 6,
                            children: _scenarios
                                .map(
                                  (sc) => ChoiceChip(
                                    label: Text(sc.$2, style: const TextStyle(fontSize: 12)),
                                    selected: data.activeScenario == sc.$1,
                                    selectedColor: AppTheme.lightGreen,
                                    onSelected: (_) => app.simulateSensorScenario(sc.$1),
                                  ),
                                )
                                .toList(),
                          ),
                        ],
                      ),
                    ),
                  ),

                  if (data.latest.abnormalFlags.isNotEmpty) ...[
                    const SizedBox(height: 10),
                    DisclaimerBanner(
                      text: 'Abnormal readings: ${data.latest.abnormalFlags.join(' • ')}',
                      color: AppTheme.critical,
                      icon: Icons.warning_amber_rounded,
                    ),
                  ],
                  if (data.latest.missingSensors.isNotEmpty) ...[
                    const SizedBox(height: 8),
                    DisclaimerBanner(
                      text: 'Missing / Optional sensors: ${data.latest.missingSensors.join(', ')}',
                      color: AppTheme.info,
                      icon: Icons.sensors_off_outlined,
                    ),
                  ],

                  const SizedBox(height: 12),

                  // All ESP32 Sensors Grid
                  GridView.count(
                    crossAxisCount: 2,
                    shrinkWrap: true,
                    physics: const NeverScrollableScrollPhysics(),
                    mainAxisSpacing: 10,
                    crossAxisSpacing: 10,
                    childAspectRatio: 1.45,
                    children: [
                      MetricTileCard(
                        label: 'BME280 Air Temp',
                        value: '${data.latest.temperatureC.toStringAsFixed(1)} °C',
                        icon: Icons.thermostat_rounded,
                        accent: AppTheme.warning,
                        subtitle: data.latest.stationCode,
                      ),
                      MetricTileCard(
                        label: 'BME280 Humidity',
                        value: '${data.latest.humidityPct.toStringAsFixed(1)} %',
                        icon: Icons.water_drop_rounded,
                        accent: AppTheme.info,
                        subtitle: '${data.latest.pressureHpa.toStringAsFixed(1)} hPa',
                      ),
                      MetricTileCard(
                        label: 'Soil Moisture',
                        value: '${data.latest.soilMoisturePct.toStringAsFixed(1)} %',
                        icon: Icons.grass_rounded,
                        accent: AppTheme.primary,
                        subtitle: 'Capacitive probe',
                      ),
                      MetricTileCard(
                        label: 'Rain Gauge',
                        value: '${data.latest.rainfallMm.toStringAsFixed(1)} mm',
                        icon: Icons.grain_rounded,
                        accent: AppTheme.secondary,
                        subtitle: DateFormat('HH:mm').format(data.latest.timestamp),
                      ),
                      MetricTileCard(
                        label: 'Leaf Wetness',
                        value: '${data.latest.leafWetnessHours.toStringAsFixed(1)} h',
                        icon: Icons.opacity_rounded,
                        accent: AppTheme.secondary,
                        subtitle: '${data.latest.leafWetnessPct.toStringAsFixed(0)}% surface',
                      ),
                      MetricTileCard(
                        label: 'DS18B20 Soil Temp',
                        value: '${data.latest.soilTemperatureC.toStringAsFixed(1)} °C',
                        icon: Icons.device_thermostat_rounded,
                        accent: AppTheme.primary,
                        subtitle: 'Root zone',
                      ),
                      MetricTileCard(
                        label: 'Anemometer Wind',
                        value: '${data.latest.windSpeedKmh.toStringAsFixed(1)} km/h',
                        icon: Icons.air_rounded,
                        accent: AppTheme.info,
                        subtitle: data.latest.zoneName,
                      ),
                      MetricTileCard(
                        label: 'Station Status',
                        value: data.latest.connectionStatus.toUpperCase(),
                        icon: Icons.router_rounded,
                        accent: statusColor(data.latest.connectionStatus),
                        subtitle: data.protocolsReady.first,
                      ),
                    ],
                  ),

                  const SizedBox(height: 14),

                  // Daily / Weekly Historical Chart
                  Card(
                    child: Padding(
                      padding: const EdgeInsets.all(14),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Row(
                            mainAxisAlignment: MainAxisAlignment.spaceBetween,
                            children: [
                              const Text('Historical Trend', style: TextStyle(fontWeight: FontWeight.w800, fontSize: 15.5)),
                              SegmentedButton<String>(
                                segments: const [
                                  ButtonSegment(value: 'daily', label: Text('Daily')),
                                  ButtonSegment(value: 'weekly', label: Text('Weekly')),
                                ],
                                selected: {app.sensorHistoryRange},
                                onSelectionChanged: (s) => app.switchSensorHistoryRange(s.first),
                              ),
                            ],
                          ),
                          const SizedBox(height: 10),
                          SingleChildScrollView(
                            scrollDirection: Axis.horizontal,
                            child: Row(
                              children: [
                                _chip('temperature', 'Air Temp'),
                                _chip('humidity', 'Humidity'),
                                _chip('soil_moisture', 'Soil Moisture'),
                                _chip('leaf_wetness', 'Leaf Wetness'),
                                _chip('rainfall', 'Rainfall'),
                                _chip('wind_speed', 'Wind'),
                              ],
                            ),
                          ),
                          const SizedBox(height: 12),
                          SensorChartWidget(
                            points: app.sensorHistory?.points ?? const [],
                            selectedMetric: _selectedMetric,
                          ),
                        ],
                      ),
                    ),
                  ),
                ],
              ),
            ),
    );
  }

  Widget _chip(String key, String label) {
    return Padding(
      padding: const EdgeInsets.only(right: 6),
      child: ChoiceChip(
        label: Text(label, style: const TextStyle(fontSize: 12)),
        selected: _selectedMetric == key,
        selectedColor: AppTheme.lightGreen,
        onSelected: (_) => setState(() => _selectedMetric = key),
      ),
    );
  }
}
