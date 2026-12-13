import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../../core/localization/app_localizations.dart';
import '../../core/theme/app_theme.dart';
import '../../providers/app_provider.dart';
import '../../widgets/charts/risk_forecast_chart.dart';
import '../../widgets/common/common_widgets.dart';

class RiskPredictionScreen extends StatefulWidget {
  const RiskPredictionScreen({super.key});

  @override
  State<RiskPredictionScreen> createState() => _RiskPredictionScreenState();
}

class _RiskPredictionScreenState extends State<RiskPredictionScreen> {
  double _temp = 18.2;
  double _humidity = 85.0;
  double _rain72h = 14.2;
  double _wetness = 10.0;
  double _soil = 32.0;
  String _stage = 'flowering';
  bool _recomputing = false;

  @override
  Widget build(BuildContext context) {
    final loc = AppLocalizations.of(context);
    final app = context.watch<AppProvider>();
    final risk = app.riskAssessment;

    return Scaffold(
      appBar: AppBar(title: Text(loc.t('risk_prediction'))),
      body: risk == null
          ? const Center(child: CircularProgressIndicator(color: AppTheme.primary))
          : ListView(
              padding: const EdgeInsets.fromLTRB(16, 12, 16, 28),
              children: [
                DisclaimerBanner(
                  text: risk.scientificDisclaimer,
                  color: AppTheme.warning,
                  icon: Icons.science_outlined,
                ),
                const SizedBox(height: 12),

                // Overall Score Card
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
                              '${risk.riskScore.toStringAsFixed(1)} / 100',
                              style: const TextStyle(fontSize: 28, fontWeight: FontWeight.w800),
                            ),
                            StatusPill(label: risk.riskLevel, color: statusColor(risk.riskLevel)),
                          ],
                        ),
                        const SizedBox(height: 8),
                        Text(
                          'Model: ${risk.modelMode}',
                          style: const TextStyle(fontSize: 12, color: AppTheme.mutedText),
                        ),
                        const SizedBox(height: 8),
                        Wrap(
                          spacing: 6,
                          runSpacing: 6,
                          children: risk.diseaseCategoriesAtRisk
                              .map((d) => StatusPill(label: d, color: AppTheme.primary))
                              .toList(),
                        ),
                      ],
                    ),
                  ),
                ),

                const SizedBox(height: 14),

                // What-If Microclimate Estimator
                Card(
                  child: Padding(
                    padding: const EdgeInsets.all(14),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        const SectionHeader(title: 'Environmental Inputs'),
                        _slider('Air Temp (°C)', _temp, 5, 45, (v) => setState(() => _temp = v)),
                        _slider('Relative Humidity (%)', _humidity, 20, 100, (v) => setState(() => _humidity = v)),
                        _slider('72h Rainfall (mm)', _rain72h, 0, 80, (v) => setState(() => _rain72h = v)),
                        _slider('Leaf Wetness (h)', _wetness, 0, 24, (v) => setState(() => _wetness = v)),
                        _slider('Soil Moisture (%)', _soil, 10, 60, (v) => setState(() => _soil = v)),
                        DropdownButtonFormField<String>(
                          initialValue: _stage,
                          decoration: const InputDecoration(labelText: 'Phenological Growth Stage'),
                          items: const [
                            DropdownMenuItem(value: 'dormancy', child: Text('Dormancy')),
                            DropdownMenuItem(value: 'budbreak', child: Text('Budbreak')),
                            DropdownMenuItem(value: 'flowering', child: Text('Flowering')),
                            DropdownMenuItem(value: 'fruit_set', child: Text('Fruit Set')),
                            DropdownMenuItem(value: 'pit_hardening', child: Text('Pit Hardening')),
                            DropdownMenuItem(value: 'veraison', child: Text('Veraison')),
                            DropdownMenuItem(value: 'harvest', child: Text('Harvest')),
                          ],
                          onChanged: (v) => setState(() => _stage = v ?? 'flowering'),
                        ),
                        const SizedBox(height: 12),
                        SizedBox(
                          width: double.infinity,
                          child: ElevatedButton.icon(
                            onPressed: _recomputing
                                ? null
                                : () async {
                                    setState(() => _recomputing = true);
                                    await app.evaluateCustomRisk(
                                      temperatureC: _temp,
                                      humidityPct: _humidity,
                                      rainfallMm72h: _rain72h,
                                      leafWetnessHours: _wetness,
                                      soilMoisturePct: _soil,
                                      growthStage: _stage,
                                    );
                                    if (mounted) setState(() => _recomputing = false);
                                  },
                            icon: const Icon(Icons.calculate_rounded),
                            label: const Text('Recalculate Environmental Risk'),
                          ),
                        ),
                      ],
                    ),
                  ),
                ),

                const SizedBox(height: 14),

                // 5-Day Forecast Chart
                Card(
                  child: Padding(
                    padding: const EdgeInsets.all(14),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        const SectionHeader(title: 'Short-Term Environmental Trend'),
                        RiskForecastChart(forecast: risk.shortTermForecast),
                      ],
                    ),
                  ),
                ),

                const SizedBox(height: 14),

                // Contributing Factors
                Card(
                  child: Padding(
                    padding: const EdgeInsets.all(14),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        const SectionHeader(title: 'Contributing Environmental Factors'),
                        ...risk.contributingFactors.map(
                          (f) => Padding(
                            padding: const EdgeInsets.only(bottom: 10),
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Row(
                                  mainAxisAlignment: MainAxisAlignment.spaceBetween,
                                  children: [
                                    Text('${f.factorName} (${f.currentValue})',
                                        style: const TextStyle(fontWeight: FontWeight.w700)),
                                    StatusPill(label: f.impactLevel, color: statusColor(f.impactLevel)),
                                  ],
                                ),
                                const SizedBox(height: 4),
                                LinearProgressIndicator(
                                  value: (f.contributionScore / 100).clamp(0.0, 1.0),
                                  color: statusColor(f.impactLevel),
                                  backgroundColor: AppTheme.lightGreen,
                                ),
                                const SizedBox(height: 4),
                                Text(f.explanation, style: const TextStyle(fontSize: 12, color: AppTheme.mutedText)),
                              ],
                            ),
                          ),
                        ),
                      ],
                    ),
                  ),
                ),

                const SizedBox(height: 14),

                Card(
                  child: Padding(
                    padding: const EdgeInsets.all(14),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        const SectionHeader(title: 'Recommended Monitoring Actions'),
                        ...risk.recommendedMonitoringActions.map(
                          (a) => Padding(
                            padding: const EdgeInsets.only(bottom: 6),
                            child: Row(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                const Icon(Icons.visibility_outlined, size: 17, color: AppTheme.primary),
                                const SizedBox(width: 8),
                                Expanded(child: Text(a, style: const TextStyle(fontSize: 13))),
                              ],
                            ),
                          ),
                        ),
                      ],
                    ),
                  ),
                ),
              ],
            ),
    );
  }

  Widget _slider(String label, double val, double min, double max, ValueChanged<double> onChanged) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          mainAxisAlignment: MainAxisAlignment.spaceBetween,
          children: [
            Text(label, style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w600)),
            Text(val.toStringAsFixed(1), style: const TextStyle(fontWeight: FontWeight.w700, color: AppTheme.primary)),
          ],
        ),
        Slider(
          value: val.clamp(min, max),
          min: min,
          max: max,
          activeColor: AppTheme.primary,
          onChanged: onChanged,
        ),
      ],
    );
  }
}
