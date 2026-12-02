import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:shared_preferences/shared_preferences.dart';

final onboardingStorageProvider = Provider<OnboardingStorage>((ref) {
  throw StateError('OnboardingStorage must be overridden at app startup.');
});

class OnboardingStorage {
  OnboardingStorage(this._preferences);

  static const _completionKey = 'has_completed_onboarding';

  final SharedPreferences _preferences;

  bool get hasCompletedOnboarding =>
      _preferences.getBool(_completionKey) ?? false;

  Future<void> completeOnboarding() =>
      _preferences.setBool(_completionKey, true);
}
