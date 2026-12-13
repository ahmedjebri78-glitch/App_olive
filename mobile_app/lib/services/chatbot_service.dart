import '../models/chat_models.dart';
import 'api_service.dart';

class ChatbotApiReply {
  final String reply;
  final String detectedLanguage;
  final bool isDemoMode;
  final List<RagSource> ragSources;
  final String safetyNote;

  const ChatbotApiReply({
    required this.reply,
    required this.detectedLanguage,
    required this.isDemoMode,
    required this.ragSources,
    required this.safetyNote,
  });
}

class ChatbotService {
  final ApiService api;

  ChatbotService(this.api);

  Future<ChatbotApiReply> sendMessage({
    required String message,
    required String farmId,
    String preferredLanguage = 'auto',
  }) async {
    try {
      final resp = await api.dio.post(
        '/chatbot/message',
        data: {
          'message': message,
          'farm_id': farmId,
          'preferred_language': preferredLanguage,
          'include_farm_context': true,
        },
      );
      api.backendReachable = true;
      final data = resp.data as Map<String, dynamic>;
      final sources = (data['rag_sources'] as List? ?? [])
          .map((e) => RagSource.fromJson(e as Map<String, dynamic>))
          .toList();
      return ChatbotApiReply(
        reply: data['reply'] as String,
        detectedLanguage: data['detected_language'] as String? ?? 'fr',
        isDemoMode: data['is_demo_mode'] as bool? ?? true,
        ragSources: sources,
        safetyNote: data['safety_note'] as String? ?? '',
      );
    } catch (_) {
      api.backendReachable = false;
      final isAr = RegExp(r'[\u0600-\u06FF]').hasMatch(message) || preferredLanguage == 'ar';
      final isEn = !isAr && preferredLanguage == 'en';
      if (isAr) {
        return const ChatbotApiReply(
          reply:
              '[وضع الدردشة المحلي التجريبي]\nمرض عين الطاووس ينشط في الرطوبة العالية (87.5% في بيانات المحاكاة الحالية) وبلل الأوراق الطويل. يُنصح بالتقليم لتحسين التهوية واستشارة مهندس زراعي قبل أي علاج كيميائي.',
          detectedLanguage: 'ar',
          isDemoMode: true,
          ragSources: [
            RagSource(
              docKey: 'kb-peacock-spot',
              title: 'Peacock Spot (Olive Leaf Spot)',
              source: 'IOC / EPPO Guidelines',
              publicationDate: '2023-06',
              diseaseCategory: 'fungal_disease',
              referenceUrl: 'https://www.internationaloliveoil.org/',
            ),
          ],
          safetyNote: 'إرشاد ذكي مساعد فقط — لا يغني عن المهندس الزراعي.',
        );
      }
      if (isEn) {
        return const ChatbotApiReply(
          reply:
              '[Offline Demo Chatbot Mode]\nYour simulated orchard sensors show 87.5% humidity and 10.5h leaf wetness—conditions favorable for Peacock Spot. Focus on dry-weather canopy aeration pruning and on-site scouting. No pesticide dosages are generated.',
          detectedLanguage: 'en',
          isDemoMode: true,
          ragSources: [
            RagSource(
              docKey: 'kb-peacock-spot',
              title: 'Peacock Spot (Olive Leaf Spot)',
              source: 'IOC / EPPO Guidelines',
              publicationDate: '2023-06',
              diseaseCategory: 'fungal_disease',
              referenceUrl: 'https://www.internationaloliveoil.org/',
            ),
          ],
          safetyNote: 'AI advisory only — consult a certified agronomist.',
        );
      }
      return const ChatbotApiReply(
        reply:
            '[Mode Démo Local – Hors ligne]\nLes capteurs simulés indiquent 87,5 % d\'humidité et 10,5 h d\'humectation des feuilles, favorables à l\'œil de paon. Privilégiez la taille d\'aération par temps sec et l\'observation des feuilles basses. Aucun dosage de pesticide n\'est généré.',
        detectedLanguage: 'fr',
        isDemoMode: true,
        ragSources: [
          RagSource(
            docKey: 'kb-peacock-spot',
            title: 'Peacock Spot (Olive Leaf Spot)',
            source: 'IOC / EPPO Guidelines',
            publicationDate: '2023-06',
            diseaseCategory: 'fungal_disease',
            referenceUrl: 'https://www.internationaloliveoil.org/',
          ),
        ],
        safetyNote: 'Assistance IA uniquement — consultez un agronome agréé.',
      );
    }
  }

  Future<void> clearHistory(String farmId) async {
    try {
      await api.dio.delete('/chatbot/history', queryParameters: {'farm_id': farmId});
    } catch (_) {}
  }
}
