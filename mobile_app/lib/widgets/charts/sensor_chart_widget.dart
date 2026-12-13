import 'package:fl_chart/fl_chart.dart';
import 'package:flutter/material.dart';

import '../../core/theme/app_theme.dart';
import '../../models/sensor_models.dart';

class SensorChartWidget extends StatelessWidget {
  final List<SensorHistoryPoint> points;
  final String selectedMetric;

  const SensorChartWidget({
    super.key,
    required this.points,
    required this.selectedMetric,
  });

  double _valueFor(SensorHistoryPoint p) {
    switch (selectedMetric) {
      case 'humidity':
        return p.humidityPct;
      case 'soil_moisture':
        return p.soilMoisturePct;
      case 'leaf_wetness':
        return p.leafWetnessHours;
      case 'rainfall':
        return p.rainfallMm;
      case 'wind_speed':
        return p.windSpeedKmh;
      case 'soil_temp':
        return p.soilTemperatureC;
      case 'temperature':
      default:
        return p.temperatureC;
    }
  }

  Color _lineColor() {
    switch (selectedMetric) {
      case 'humidity':
        return AppTheme.info;
      case 'soil_moisture':
        return AppTheme.primary;
      case 'leaf_wetness':
        return AppTheme.secondary;
      case 'rainfall':
        return const Color(0xFF1D4E89);
      case 'wind_speed':
        return const Color(0xFF5D6D62);
      default:
        return AppTheme.warning;
    }
  }

  @override
  Widget build(BuildContext context) {
    if (points.isEmpty) {
      return const SizedBox(
        height: 180,
        child: Center(child: Text('No sensor history available.')),
      );
    }

    final spots = <FlSpot>[];
    double minVal = double.infinity;
    double maxVal = double.negativeInfinity;
    for (var i = 0; i < points.length; i++) {
      final v = _valueFor(points[i]);
      spots.add(FlSpot(i.toDouble(), v));
      if (v < minVal) minVal = v;
      if (v > maxVal) maxVal = v;
    }
    final pad = ((maxVal - minVal) * 0.25).clamp(2.0, 15.0);
    final color = _lineColor();

    return SizedBox(
      height: 205,
      child: LineChart(
        LineChartData(
          minY: (minVal - pad).clamp(0.0, double.infinity),
          maxY: maxVal + pad,
          gridData: FlGridData(
            show: true,
            drawVerticalLine: false,
            getDrawingHorizontalLine: (_) =>
                const FlLine(color: AppTheme.cardBorder, strokeWidth: 1),
          ),
          borderData: FlBorderData(show: false),
          titlesData: FlTitlesData(
            topTitles: const AxisTitles(sideTitles: SideTitles(showTitles: false)),
            rightTitles: const AxisTitles(sideTitles: SideTitles(showTitles: false)),
            leftTitles: AxisTitles(
              sideTitles: SideTitles(
                showTitles: true,
                reservedSize: 36,
                getTitlesWidget: (v, _) => Text(
                  v.toStringAsFixed(0),
                  style: const TextStyle(fontSize: 10, color: AppTheme.mutedText),
                ),
              ),
            ),
            bottomTitles: AxisTitles(
              sideTitles: SideTitles(
                showTitles: true,
                interval: points.length > 8 ? 3 : 1,
                getTitlesWidget: (v, _) {
                  final idx = v.toInt();
                  if (idx < 0 || idx >= points.length) return const SizedBox.shrink();
                  return Padding(
                    padding: const EdgeInsets.only(top: 6),
                    child: Text(
                      points[idx].label,
                      style: const TextStyle(fontSize: 10, color: AppTheme.mutedText),
                    ),
                  );
                },
              ),
            ),
          ),
          lineBarsData: [
            LineChartBarData(
              spots: spots,
              isCurved: true,
              color: color,
              barWidth: 3,
              dotData: const FlDotData(show: true),
              belowBarData: BarAreaData(
                show: true,
                color: color.withValues(alpha: 0.14),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
