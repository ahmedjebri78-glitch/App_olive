import 'dart:typed_data';
import 'package:flutter/material.dart';

import '../../core/theme/app_theme.dart';
import '../../models/disease_models.dart';

/// Displays uploaded leaf/fruit/branch bytes (or demo olive illustration) with bounding-box overlays.
class AffectedAreaOverlay extends StatelessWidget {
  final Uint8List? imageBytes;
  final String plantPart;
  final List<AffectedRegion> regions;
  final bool showOverlay;

  const AffectedAreaOverlay({
    super.key,
    this.imageBytes,
    required this.plantPart,
    required this.regions,
    this.showOverlay = true,
  });

  @override
  Widget build(BuildContext context) {
    return AspectRatio(
      aspectRatio: 16 / 10,
      child: ClipRRect(
        borderRadius: BorderRadius.circular(16),
        child: LayoutBuilder(
          builder: (context, constraints) {
            return Stack(
              fit: StackFit.expand,
              children: [
                if (imageBytes != null && imageBytes!.isNotEmpty)
                  Image.memory(imageBytes!, fit: BoxFit.cover)
                else
                  _DemoPlantPlaceholder(plantPart: plantPart),
                if (showOverlay)
                  ...regions.map(
                    (r) => Positioned(
                      left: r.x * constraints.maxWidth,
                      top: r.y * constraints.maxHeight,
                      width: r.width * constraints.maxWidth,
                      height: r.height * constraints.maxHeight,
                      child: Container(
                        decoration: BoxDecoration(
                          color: AppTheme.critical.withValues(alpha: 0.18),
                          borderRadius: BorderRadius.circular(10),
                          border: Border.all(color: AppTheme.critical, width: 2),
                        ),
                        alignment: Alignment.topLeft,
                        padding: const EdgeInsets.all(4),
                        child: Container(
                          padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 2),
                          decoration: BoxDecoration(
                            color: AppTheme.critical,
                            borderRadius: BorderRadius.circular(6),
                          ),
                          child: Text(
                            r.label,
                            maxLines: 1,
                            overflow: TextOverflow.ellipsis,
                            style: const TextStyle(
                              color: Colors.white,
                              fontSize: 9.5,
                              fontWeight: FontWeight.w700,
                            ),
                          ),
                        ),
                      ),
                    ),
                  ),
              ],
            );
          },
        ),
      ),
    );
  }
}

class _DemoPlantPlaceholder extends StatelessWidget {
  final String plantPart;
  const _DemoPlantPlaceholder({required this.plantPart});

  @override
  Widget build(BuildContext context) {
    return Container(
      decoration: const BoxDecoration(
        gradient: LinearGradient(
          colors: [Color(0xFF284B31), Color(0xFF4C7A46), Color(0xFF7CA05B)],
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
        ),
      ),
      child: Center(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(
              plantPart == 'fruit'
                  ? Icons.circle_outlined
                  : (plantPart == 'branch' ? Icons.park_outlined : Icons.eco_rounded),
              size: 54,
              color: Colors.white.withValues(alpha: 0.85),
            ),
            const SizedBox(height: 8),
            Text(
              'Demo Sample (${plantPart.toUpperCase()})',
              style: TextStyle(
                color: Colors.white.withValues(alpha: 0.9),
                fontWeight: FontWeight.w700,
              ),
            ),
          ],
        ),
      ),
    );
  }
}
