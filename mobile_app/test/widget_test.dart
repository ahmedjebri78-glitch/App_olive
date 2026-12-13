import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:provider/provider.dart';

import 'package:oliveshield_ai/app.dart';
import 'package:oliveshield_ai/core/localization/app_localizations.dart';
import 'package:oliveshield_ai/providers/app_provider.dart';

void main() {
  test('French is the default locale and Arabic enables RTL', () {
    final fr = AppLocalizations(const Locale('fr'));
    expect(fr.isRtl, isFalse);
    expect(fr.t('nav_home'), 'Accueil');

    final ar = AppLocalizations(const Locale('ar'));
    expect(ar.isRtl, isTrue);
    expect(ar.t('nav_home'), 'الرئيسية');
  });

  testWidgets('OliveShieldApp builds splash screen cleanly', (tester) async {
    await tester.pumpWidget(
      ChangeNotifierProvider(
        create: (_) => AppProvider(),
        child: const OliveShieldApp(),
      ),
    );
    expect(find.text('OliveShield AI'), findsOneWidget);
  });
}
