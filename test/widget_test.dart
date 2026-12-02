import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:spend_wise/app/app.dart';
import 'package:spend_wise/core/storage/onboarding_storage.dart';
import 'package:spend_wise/features/auth/data/firebase_auth_repository.dart';
import 'package:spend_wise/features/auth/domain/auth_user.dart';
import 'package:spend_wise/features/auth/domain/auth_validators.dart';

import 'fakes/fake_auth_repository.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  setUp(() {
    SharedPreferences.setMockInitialValues({});
  });

  testWidgets('first launch moves through onboarding to auth entry', (
    tester,
  ) async {
    final fakeAuth = FakeAuthRepository();
    addTearDown(fakeAuth.dispose);
    await _pumpApp(tester, fakeAuth);

    expect(find.text('Clarity for every money move.'), findsOneWidget);
    await _finishSplash(tester);
    expect(find.text('Every money move, finally in focus.'), findsOneWidget);

    await _tapOnboardingNext(tester);
    await _tapOnboardingNext(tester);
    await _tapOnboardingNext(tester);

    expect(find.text('Your money.\nYour private space.'), findsOneWidget);
  });

  testWidgets('returning signed-out users skip onboarding', (tester) async {
    SharedPreferences.setMockInitialValues({'has_completed_onboarding': true});
    final fakeAuth = FakeAuthRepository();
    addTearDown(fakeAuth.dispose);
    await _pumpApp(tester, fakeAuth);

    await _finishSplash(tester);

    expect(find.text('Your money.\nYour private space.'), findsOneWidget);
    expect(find.text('Every money move, finally in focus.'), findsNothing);
  });

  testWidgets('returning signed-in users reach the protected home', (
    tester,
  ) async {
    SharedPreferences.setMockInitialValues({'has_completed_onboarding': true});
    final fakeAuth = FakeAuthRepository(
      initialUser: const AuthUser(
        id: 'existing-user',
        email: 'amina@example.com',
        displayName: 'Amina Latif',
        isEmailVerified: true,
      ),
    );
    addTearDown(fakeAuth.dispose);
    await _pumpApp(tester, fakeAuth);

    await _finishSplash(tester);

    expect(find.text('Welcome, Amina!'), findsOneWidget);
    expect(find.text('Firebase Auth'), findsOneWidget);
  });

  testWidgets('email and password sign-in reaches protected home', (
    tester,
  ) async {
    await tester.binding.setSurfaceSize(const Size(390, 844));
    addTearDown(() => tester.binding.setSurfaceSize(null));
    SharedPreferences.setMockInitialValues({'has_completed_onboarding': true});
    final fakeAuth = FakeAuthRepository();
    addTearDown(fakeAuth.dispose);
    await _pumpApp(tester, fakeAuth);
    await _finishSplash(tester);

    await tester.tap(find.widgetWithText(FilledButton, 'Sign in'));
    await tester.pump(const Duration(milliseconds: 450));

    await tester.enterText(
      _fieldWithin(const ValueKey('sign-in-email')),
      'Amina@Example.com',
    );
    await tester.enterText(
      _fieldWithin(const ValueKey('sign-in-password')),
      'Secure123',
    );
    await tester.tap(find.byKey(const ValueKey('sign-in-submit')));
    await tester.pump();
    await tester.pump(const Duration(milliseconds: 500));

    expect(find.text('Welcome, Amina!'), findsOneWidget);
    expect(fakeAuth.currentUser?.email, 'amina@example.com');
  });

  testWidgets('email sign-up creates an authenticated session', (tester) async {
    await tester.binding.setSurfaceSize(const Size(390, 844));
    addTearDown(() => tester.binding.setSurfaceSize(null));
    SharedPreferences.setMockInitialValues({'has_completed_onboarding': true});
    final fakeAuth = FakeAuthRepository();
    addTearDown(fakeAuth.dispose);
    await _pumpApp(tester, fakeAuth);
    await _finishSplash(tester);

    final createAccountButton = find.widgetWithText(
      OutlinedButton,
      'Create an account',
    );
    await tester.ensureVisible(createAccountButton);
    await tester.pump();
    await tester.tap(createAccountButton);
    await tester.pump(const Duration(milliseconds: 450));

    await tester.enterText(
      _fieldWithin(const ValueKey('sign-up-name')),
      'Summaya Altaf',
    );
    await tester.enterText(
      _fieldWithin(const ValueKey('sign-up-email')),
      'Summaya@Example.com',
    );
    await tester.enterText(
      _fieldWithin(const ValueKey('sign-up-password')),
      'Secure123',
    );
    await tester.enterText(
      _fieldWithin(const ValueKey('sign-up-confirm-password')),
      'Secure123',
    );

    final submit = find.byKey(const ValueKey('sign-up-submit'));
    await tester.ensureVisible(submit);
    await tester.pump();
    await tester.tap(submit);
    await tester.pump();
    await tester.pump(const Duration(milliseconds: 500));

    expect(find.text('Welcome, Summaya!'), findsOneWidget);
    expect(fakeAuth.currentUser?.email, 'summaya@example.com');
  });

  testWidgets('password reset uses a generic success confirmation', (
    tester,
  ) async {
    SharedPreferences.setMockInitialValues({'has_completed_onboarding': true});
    final fakeAuth = FakeAuthRepository();
    addTearDown(fakeAuth.dispose);
    await _pumpApp(tester, fakeAuth);
    await _finishSplash(tester);

    await tester.tap(find.widgetWithText(FilledButton, 'Sign in'));
    await tester.pump(const Duration(milliseconds: 450));
    await tester.enterText(
      _fieldWithin(const ValueKey('sign-in-email')),
      'reset@example.com',
    );
    await tester.tap(find.text('Forgot password?'));
    await tester.pump(const Duration(milliseconds: 450));

    await tester.tap(find.byKey(const ValueKey('reset-submit')));
    await tester.pump();
    await tester.pump(const Duration(milliseconds: 300));

    expect(find.text('Check your inbox.'), findsOneWidget);
    expect(fakeAuth.lastResetEmail, 'reset@example.com');
  });

  test('auth validators enforce valid email and strong passwords', () {
    expect(AuthValidators.email('not-an-email'), isNotNull);
    expect(AuthValidators.email('user@example.com'), isNull);
    expect(AuthValidators.strongPassword('short'), isNotNull);
    expect(AuthValidators.strongPassword('Strong123'), isNull);
    expect(AuthValidators.confirmPassword('Strong123', 'Strong123'), isNull);
  });
}

Future<void> _pumpApp(WidgetTester tester, FakeAuthRepository fakeAuth) async {
  final preferences = await SharedPreferences.getInstance();
  await tester.pumpWidget(
    ProviderScope(
      overrides: [
        onboardingStorageProvider.overrideWithValue(
          OnboardingStorage(preferences),
        ),
        authRepositoryProvider.overrideWithValue(fakeAuth),
      ],
      child: const SpendWiseApp(),
    ),
  );
}

Future<void> _finishSplash(WidgetTester tester) async {
  await tester.pump(const Duration(milliseconds: 2500));
  await tester.pump(const Duration(milliseconds: 500));
}

Future<void> _tapOnboardingNext(WidgetTester tester) async {
  await tester.tap(find.byKey(const ValueKey('onboarding-next-button')));
  await tester.pump();
  await tester.pump(const Duration(milliseconds: 500));
}

Finder _fieldWithin(Key key) {
  return find.descendant(
    of: find.byKey(key),
    matching: find.byType(TextFormField),
  );
}
