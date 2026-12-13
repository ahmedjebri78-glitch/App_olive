class UserProfile {
  final String id;
  final String fullName;
  final String email;
  final String preferredLanguage;
  final String farmName;
  final String farmLocation;
  final String? avatarUrl;
  final bool isDemoUser;

  const UserProfile({
    required this.id,
    required this.fullName,
    required this.email,
    required this.preferredLanguage,
    required this.farmName,
    required this.farmLocation,
    this.avatarUrl,
    this.isDemoUser = false,
  });

  factory UserProfile.fromJson(Map<String, dynamic> json) {
    return UserProfile(
      id: json['id'] as String? ?? 'user-demo-01',
      fullName: json['full_name'] as String? ?? 'Karim Ben Salah',
      email: json['email'] as String? ?? 'karim.oliveshield@demo.local',
      preferredLanguage: json['preferred_language'] as String? ?? 'fr',
      farmName: json['farm_name'] as String? ?? 'Domaine El Zeitoun',
      farmLocation: json['farm_location'] as String? ?? 'Sfax, Tunisia',
      avatarUrl: json['avatar_url'] as String?,
      isDemoUser: json['is_demo_user'] as bool? ?? false,
    );
  }
}

class AuthSession {
  final String accessToken;
  final UserProfile user;

  const AuthSession({required this.accessToken, required this.user});

  factory AuthSession.fromJson(Map<String, dynamic> json) {
    return AuthSession(
      accessToken: json['access_token'] as String? ?? '',
      user: UserProfile.fromJson(json['user'] as Map<String, dynamic>),
    );
  }
}
