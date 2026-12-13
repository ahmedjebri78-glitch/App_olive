import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:provider/provider.dart';

import '../../core/localization/app_localizations.dart';
import '../../core/theme/app_theme.dart';
import '../../providers/app_provider.dart';

class LoginScreen extends StatefulWidget {
  const LoginScreen({super.key});

  @override
  State<LoginScreen> createState() => _LoginScreenState();
}

class _LoginScreenState extends State<LoginScreen> {
  final _emailCtrl = TextEditingController(text: 'karim.oliveshield@demo.local');
  final _passCtrl = TextEditingController(text: 'oliveshield2026');
  bool _submitting = false;
  String? _error;

  @override
  void dispose() {
    _emailCtrl.dispose();
    _passCtrl.dispose();
    super.dispose();
  }

  Future<void> _submit() async {
    setState(() {
      _submitting = true;
      _error = null;
    });
    final err = await context.read<AppProvider>().login(_emailCtrl.text.trim(), _passCtrl.text);
    if (!mounted) return;
    setState(() => _submitting = false);
    if (err == null) {
      context.go('/home');
    } else {
      setState(() => _error = err);
    }
  }

  Future<void> _demoEnter() async {
    setState(() => _submitting = true);
    await context.read<AppProvider>().loginWithDemo();
    if (!mounted) return;
    setState(() => _submitting = false);
    context.go('/home');
  }

  @override
  Widget build(BuildContext context) {
    final loc = AppLocalizations.of(context);
    final app = context.watch<AppProvider>();

    return Scaffold(
      body: SafeArea(
        child: Center(
          child: SingleChildScrollView(
            padding: const EdgeInsets.all(24),
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 420),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Row(
                    mainAxisAlignment: MainAxisAlignment.end,
                    children: [
                      SegmentedButton<String>(
                        segments: const [
                          ButtonSegment(value: 'fr', label: Text('FR')),
                          ButtonSegment(value: 'ar', label: Text('AR')),
                          ButtonSegment(value: 'en', label: Text('EN')),
                        ],
                        selected: {app.locale.languageCode},
                        onSelectionChanged: (s) => app.setLanguage(s.first),
                      ),
                    ],
                  ),
                  const SizedBox(height: 18),
                  const Icon(Icons.shield_outlined, size: 54, color: AppTheme.primary),
                  const SizedBox(height: 10),
                  Text(
                    loc.t('app_name'),
                    textAlign: TextAlign.center,
                    style: const TextStyle(
                      fontSize: 26,
                      fontWeight: FontWeight.w800,
                      color: AppTheme.primary,
                    ),
                  ),
                  const SizedBox(height: 4),
                  Text(
                    loc.t('login_title'),
                    textAlign: TextAlign.center,
                    style: const TextStyle(fontSize: 16, color: AppTheme.mutedText),
                  ),
                  const SizedBox(height: 24),
                  TextField(
                    controller: _emailCtrl,
                    keyboardType: TextInputType.emailAddress,
                    decoration: InputDecoration(
                      labelText: loc.t('email'),
                      prefixIcon: const Icon(Icons.email_outlined),
                    ),
                  ),
                  const SizedBox(height: 14),
                  TextField(
                    controller: _passCtrl,
                    obscureText: true,
                    decoration: InputDecoration(
                      labelText: loc.t('password'),
                      prefixIcon: const Icon(Icons.lock_outline),
                    ),
                  ),
                  if (_error != null) ...[
                    const SizedBox(height: 10),
                    Text(_error!, style: const TextStyle(color: AppTheme.critical, fontSize: 13)),
                  ],
                  const SizedBox(height: 18),
                  ElevatedButton(
                    onPressed: _submitting ? null : _submit,
                    child: _submitting
                        ? const SizedBox(
                            height: 20,
                            width: 20,
                            child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white),
                          )
                        : Text(loc.t('sign_in')),
                  ),
                  const SizedBox(height: 10),
                  OutlinedButton.icon(
                    onPressed: _submitting ? null : _demoEnter,
                    icon: const Icon(Icons.play_circle_outline_rounded),
                    label: Text(loc.t('demo_enter')),
                  ),
                  const SizedBox(height: 14),
                  TextButton(
                    onPressed: () => context.go('/register'),
                    child: Text(loc.t('no_account')),
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}
