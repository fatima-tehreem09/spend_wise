class AuthUser {
  const AuthUser({
    required this.id,
    required this.email,
    required this.displayName,
    required this.isEmailVerified,
  });

  final String id;
  final String email;
  final String displayName;
  final bool isEmailVerified;

  String get firstName {
    final trimmedName = displayName.trim();
    if (trimmedName.isEmpty) return 'there';
    return trimmedName.split(RegExp(r'\s+')).first;
  }

  String get initials {
    final parts = displayName
        .trim()
        .split(RegExp(r'\s+'))
        .where((part) => part.isNotEmpty)
        .take(2)
        .toList();
    if (parts.isEmpty) {
      return email.isEmpty ? 'SW' : email[0].toUpperCase();
    }
    return parts.map((part) => part[0].toUpperCase()).join();
  }
}
