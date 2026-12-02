import 'dart:async';

import 'package:spend_wise/features/auth/domain/auth_repository.dart';
import 'package:spend_wise/features/auth/domain/auth_user.dart';

class FakeAuthRepository implements AuthRepository {
  FakeAuthRepository({AuthUser? initialUser}) : _currentUser = initialUser;

  final StreamController<AuthUser?> _authController =
      StreamController<AuthUser?>.broadcast();

  AuthUser? _currentUser;
  String? lastResetEmail;

  @override
  Stream<AuthUser?> get authStateChanges => _authController.stream;

  @override
  AuthUser? get currentUser => _currentUser;

  @override
  Future<void> signIn({required String email, required String password}) async {
    _currentUser = AuthUser(
      id: 'test-user',
      email: email.trim().toLowerCase(),
      displayName: 'Amina',
      isEmailVerified: true,
    );
    _authController.add(_currentUser);
  }

  @override
  Future<void> signUp({
    required String name,
    required String email,
    required String password,
  }) async {
    _currentUser = AuthUser(
      id: 'new-user',
      email: email.trim().toLowerCase(),
      displayName: name.trim(),
      isEmailVerified: false,
    );
    _authController.add(_currentUser);
  }

  @override
  Future<void> sendPasswordResetEmail({required String email}) async {
    lastResetEmail = email.trim().toLowerCase();
  }

  @override
  Future<void> signOut() async {
    _currentUser = null;
    _authController.add(null);
  }

  Future<void> dispose() => _authController.close();
}
