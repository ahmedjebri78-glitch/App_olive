import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import 'package:provider/provider.dart';

import '../../core/theme/app_theme.dart';
import '../../models/chat_models.dart';
import '../../providers/app_provider.dart';
import '../../widgets/common/common_widgets.dart';

class ChatbotScreen extends StatefulWidget {
  const ChatbotScreen({super.key});

  @override
  State<ChatbotScreen> createState() => _ChatbotScreenState();
}

class _ChatbotScreenState extends State<ChatbotScreen> {
  final TextEditingController _ctrl = TextEditingController();
  final ScrollController _scroll = ScrollController();

  static const _suggestedQuestions = [
    'What is Peacock Spot disease?',
    'What causes Anthracnose?',
    'How can I protect my olive trees?',
    'What does my latest AI diagnosis mean?',
    'What are the favorable conditions for olive diseases?',
    'Why is my olive tree losing leaves?',
  ];

  @override
  void dispose() {
    _ctrl.dispose();
    _scroll.dispose();
    super.dispose();
  }

  Future<void> _send([String? preset]) async {
    final text = (preset ?? _ctrl.text).trim();
    if (text.isEmpty) return;
    if (preset == null) _ctrl.clear();
    await context.read<AppProvider>().sendChatMessage(text);
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (_scroll.hasClients) {
        _scroll.animateTo(
          _scroll.position.maxScrollExtent,
          duration: const Duration(milliseconds: 250),
          curve: Curves.easeOut,
        );
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    final app = context.watch<AppProvider>();

    return Column(
      children: [
        Padding(
          padding: const EdgeInsets.fromLTRB(16, 10, 16, 6),
          child: Row(
            children: [
              const Expanded(
                child: DisclaimerBanner(
                  text: 'OliveShield AI Assistant (RAG Knowledge Base) — Never invents pesticide dosages.',
                  icon: Icons.verified_user_outlined,
                  color: AppTheme.primary,
                ),
              ),
              const SizedBox(width: 8),
              IconButton(
                tooltip: 'Clear conversation',
                onPressed: app.clearChat,
                icon: const Icon(Icons.delete_outline_rounded, color: AppTheme.mutedText),
              ),
            ],
          ),
        ),
        SizedBox(
          height: 40,
          child: ListView.separated(
            scrollDirection: Axis.horizontal,
            padding: const EdgeInsets.symmetric(horizontal: 16),
            itemCount: _suggestedQuestions.length,
            separatorBuilder: (_, __) => const SizedBox(width: 8),
            itemBuilder: (_, i) => ActionChip(
              label: Text(_suggestedQuestions[i], style: const TextStyle(fontSize: 12)),
              onPressed: () => _send(_suggestedQuestions[i]),
            ),
          ),
        ),
        const SizedBox(height: 6),
        Expanded(
          child: ListView.builder(
            controller: _scroll,
            padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
            itemCount: app.chatMessages.length + (app.isChatTyping ? 1 : 0),
            itemBuilder: (context, idx) {
              if (idx >= app.chatMessages.length) {
                return const Align(
                  alignment: Alignment.centerLeft,
                  child: Padding(
                    padding: EdgeInsets.symmetric(vertical: 8),
                    child: StatusPill(label: 'OliveShield AI is thinking...', color: AppTheme.primary),
                  ),
                );
              }
              return _Bubble(msg: app.chatMessages[idx]);
            },
          ),
        ),
        SafeArea(
          top: false,
          child: Padding(
            padding: const EdgeInsets.fromLTRB(12, 6, 12, 10),
            child: Row(
              children: [
                Expanded(
                  child: TextField(
                    controller: _ctrl,
                    textInputAction: TextInputAction.send,
                    onSubmitted: (_) => _send(),
                    decoration: const InputDecoration(
                      hintText: 'FR / العربية / English...',
                      contentPadding: EdgeInsets.symmetric(horizontal: 14, vertical: 12),
                    ),
                  ),
                ),
                const SizedBox(width: 8),
                ElevatedButton(
                  onPressed: app.isChatTyping ? null : () => _send(),
                  style: ElevatedButton.styleFrom(
                    padding: const EdgeInsets.all(14),
                    shape: const CircleBorder(),
                  ),
                  child: const Icon(Icons.send_rounded),
                ),
              ],
            ),
          ),
        ),
      ],
    );
  }
}

class _Bubble extends StatelessWidget {
  final ChatMessage msg;
  const _Bubble({required this.msg});

  @override
  Widget build(BuildContext context) {
    final isRtl = RegExp(r'[\u0600-\u06FF]').hasMatch(msg.text);
    return Align(
      alignment: msg.isUser ? Alignment.centerRight : Alignment.centerLeft,
      child: Container(
        margin: const EdgeInsets.only(bottom: 10),
        padding: const EdgeInsets.all(13),
        constraints: BoxConstraints(maxWidth: MediaQuery.of(context).size.width * 0.84),
        decoration: BoxDecoration(
          color: msg.isUser ? AppTheme.primary : AppTheme.surfaceWhite,
          borderRadius: BorderRadius.circular(16),
          border: msg.isUser ? null : Border.all(color: AppTheme.cardBorder),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Directionality(
              textDirection: isRtl ? TextDirection.rtl : TextDirection.ltr,
              child: Text(
                msg.text,
                style: TextStyle(
                  color: msg.isUser ? Colors.white : AppTheme.darkText,
                  fontSize: 13.5,
                  height: 1.4,
                ),
              ),
            ),
            if (!msg.isUser && msg.ragSources.isNotEmpty) ...[
              const SizedBox(height: 8),
              Wrap(
                spacing: 6,
                runSpacing: 4,
                children: msg.ragSources
                    .map(
                      (s) => Container(
                        padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
                        decoration: BoxDecoration(
                          color: AppTheme.lightGreen,
                          borderRadius: BorderRadius.circular(10),
                        ),
                        child: Text(
                          '${s.title} (${s.publicationDate})',
                          style: const TextStyle(fontSize: 10.5, fontWeight: FontWeight.w600, color: AppTheme.primary),
                        ),
                      ),
                    )
                    .toList(),
              ),
            ],
            const SizedBox(height: 4),
            Text(
              DateFormat('HH:mm').format(msg.timestamp),
              style: TextStyle(
                fontSize: 10,
                color: msg.isUser ? Colors.white.withValues(alpha: 0.75) : AppTheme.mutedText,
              ),
            ),
          ],
        ),
      ),
    );
  }
}
