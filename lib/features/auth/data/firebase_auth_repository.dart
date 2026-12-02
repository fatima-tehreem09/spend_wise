import 'package:firebase_auth/firebase_auth.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../domain/auth_failure.dart';
import '../domain/auth_repository.dart';
import '../domain/auth_user.dart';

final firebaseAuthProvider = Provider<FirebaseAuth>((ref) {
  return FirebaseAuth.instance;
});

final authRepositoryProvider = Provider<AuthRepository>((ref) {
  return FirebaseAuthRepository(ref.watch(firebaseAuthProvider));
});

class FirebaseAuthRepository implements AuthRepository {
  FirebaseAuthRepository(this._auth);

  final FirebaseAuth _auth;

  @override
  Stream<AuthUser?> get authStateChanges =>
      _auth.userChanges().map(_mapFirebaseUser);

  @override
  AuthUser? get currentUser => _mapFirebaseUser(_auth.currentUser);

  @override
  Future<void> signIn({required String email, required String password}) async {
    try {
      await _auth.signInWithEmailAndPassword(
        email: _normalizeEmail(email),
        password: password,
      );
    } on FirebaseAuthException catch (error) {
      throw _mapFirebaseException(error);
    } catch (_) {
      throw const AuthFailure(
        'We could not sign you in. Please try again.',
        code: 'sign-in-failed',
      );
    }
  }

  @override
  Future<void> signUp({
    required String name,
    required String email,
    required String password,
  }) async {
    try {
      final credential = await _auth.createUserWithEmailAndPassword(
        email: _normalizeEmail(email),
        password: password,
      );
      final user = credential.user;
      if (user == null) {
        throw const AuthFailure(
          'Your account could not be created. Please try again.',
          code: 'account-creation-failed',
        );
      }

      // Account creation succeeded even if this optional profile update is
      // interrupted. The name can be synchronized again with PostgreSQL later.
      try {
        await user.updateDisplayName(name.trim());
        await user.reload();
      } on FirebaseAuthException {
        // Keep the valid Firebase account and allow the user to continue.
      }
    } on FirebaseAuthException catch (error) {
      throw _mapFirebaseException(error);
    } on AuthFailure {
      rethrow;
    } catch (_) {
      throw const AuthFailure(
        'Your account could not be created. Please try again.',
        code: 'account-creation-failed',
      );
    }
  }

  @override
  Future<void> sendPasswordResetEmail({required String email}) async {
    try {
      await _auth.sendPasswordResetEmail(email: _normalizeEmail(email));
    } on FirebaseAuthException catch (error) {
      // Keep this response account-enumeration safe. The UI always shows the
      // same confirmation whether or not an account exists for this email.
      if (error.code == 'user-not-found') return;
      throw _mapFirebaseException(error);
    } catch (_) {
      throw const AuthFailure(
        'We could not send the reset link. Please try again.',
        code: 'password-reset-failed',
      );
    }
  }

  @override
  Future<void> signOut() async {
    try {
      await _auth.signOut();
    } on FirebaseAuthException catch (error) {
      throw _mapFirebaseException(error);
    } catch (_) {
      throw const AuthFailure(
        'We could not sign you out. Please try again.',
        code: 'sign-out-failed',
      );
    }
  }

  String _normalizeEmail(String email) => email.trim().toLowerCase();

  AuthUser? _mapFirebaseUser(User? user) {
    if (user == null) return null;

    return AuthUser(
      id: user.uid,
      email: user.email ?? '',
      displayName: user.displayName ?? '',
      isEmailVerified: user.emailVerified,
    );
  }

  AuthFailure _mapFirebaseException(FirebaseAuthException error) {
    return switch (error.code) {
      'email-already-in-use' => const AuthFailure(
        'An account already exists for this email. Try signing in instead.',
        code: 'email-already-in-use',
      ),
      'weak-password' => const AuthFailure(
        'Choose a stronger password and try again.',
        code: 'weak-password',
      ),
      'invalid-email' => const AuthFailure(
        'Enter a valid email address.',
        code: 'invalid-email',
      ),
      'user-not-found' ||
      'wrong-password' ||
      'invalid-credential' => const AuthFailure(
        'The email or password is incorrect.',
        code: 'invalid-credential',
      ),
      'user-disabled' => const AuthFailure(
        'This account has been disabled. Contact support for help.',
        code: 'user-disabled',
      ),
      'too-many-requests' => const AuthFailure(
        'Too many attempts. Wait a moment before trying again.',
        code: 'too-many-requests',
      ),
      'network-request-failed' => const AuthFailure(
        'Check your internet connection and try again.',
        code: 'network-request-failed',
      ),
      'operation-not-allowed' => const AuthFailure(
        'Email and password sign-in is not enabled for this Firebase project.',
        code: 'operation-not-allowed',
      ),
      _ => const AuthFailure(
        'Authentication failed. Please try again.',
        code: 'unknown',
      ),
    };
  }
}
