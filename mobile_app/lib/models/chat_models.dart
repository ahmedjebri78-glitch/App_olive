class RagSource {
  final String docKey;
  final String title;
  final String source;
  final String publicationDate;
  final String diseaseCategory;
  final String referenceUrl;

  const RagSource({
    required this.docKey,
    required this.title,
    required this.source,
    required this.publicationDate,
    required this.diseaseCategory,
    required this.referenceUrl,
  });

  factory RagSource.fromJson(Map<String, dynamic> json) {
    return RagSource(
      docKey: json['doc_key'] as String? ?? '',
      title: json['title'] as String? ?? '',
      source: json['source'] as String? ?? 'OliveShield KB',
      publicationDate: json['publication_date'] as String? ?? '2024',
      diseaseCategory: json['disease_category'] as String? ?? '',
      referenceUrl: json['reference_url'] as String? ?? '',
    );
  }
}

class ChatMessage {
  final String id;
  final bool isUser;
  final String text;
  final DateTime timestamp;
  final String language;
  final bool isDemoMode;
  final List<RagSource> ragSources;
  final String safetyNote;

  const ChatMessage({
    required this.id,
    required this.isUser,
    required this.text,
    required this.timestamp,
    this.language = 'fr',
    this.isDemoMode = true,
    this.ragSources = const [],
    this.safetyNote = '',
  });
}
