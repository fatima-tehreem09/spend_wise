import 'dart:async';

import 'package:flutter/foundation.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../../core/storage/onboarding_storage.dart';
import '../../features/auth/data/firebase_auth_repository.dart';
import '../../features/auth/presentation/auth_entry_screen.dart';
import '../../features/auth/presentation/forgot_password_screen.dart';
import '../../features/auth/presentation/sign_in_screen.dart';
import '../../features/auth/presentation/sign_up_screen.dart';
import '../../features/home/presentation/authenticated_home_screen.dart';
import '../../features/onboarding/presentation/onboarding_screen.dart';
import '../../features/splash/presentation/splash_screen.dart';
import 'app_routes.dart';

final appRouterProvider = Provider<GoRouter>((ref) {
  final onboardingStorage = ref.watch(onboardingStorageProvider);
  final authRepository = ref.watch(authRepositoryProvider);
  final authRefresh = _GoRouterRefreshStream(authRepository.authStateChanges);

  final router = GoRouter(
    initialLocation: AppRoutes.splash,
    refreshListenable: authRefresh,
    redirect: (context, state) {
      final location = state.matchedLocation;
      final isSignedIn = authRepository.currentUser != null;
      final onboardingComplete = onboardingStorage.hasCompletedOnboarding;

      if (location == AppRoutes.splash) return null;

      if (!onboardingComplete) {
        return location == AppRoutes.onboarding ? null : AppRoutes.onboarding;
      }

      if (location == AppRoutes.onboarding) {
        return isSignedIn ? AppRoutes.home : AppRoutes.auth;
      }

      final isAuthLocation =
          location == AppRoutes.auth ||
          location == AppRoutes.signIn ||
          location == AppRoutes.signUp ||
          location == AppRoutes.forgotPassword;

      if (isSignedIn && isAuthLocation) return AppRoutes.home;
      if (!isSignedIn && location == AppRoutes.home) return AppRoutes.auth;

      return null;
    },
    routes: [
      GoRoute(
        path: AppRoutes.splash,
        builder: (context, state) => SplashScreen(
          onFinished: () {
            if (!onboardingStorage.hasCompletedOnboarding) {
              context.go(AppRoutes.onboarding);
            } else if (authRepository.currentUser != null) {
              context.go(AppRoutes.home);
            } else {
              context.go(AppRoutes.auth);
            }
          },
        ),
      ),
      GoRoute(
        path: AppRoutes.onboarding,
        builder: (context, state) => OnboardingScreen(
          onComplete: () async {
            await onboardingStorage.completeOnboarding();
            if (context.mounted) {
              context.go(
                authRepository.currentUser != null
                    ? AppRoutes.home
                    : AppRoutes.auth,
              );
            }
          },
        ),
      ),
      GoRoute(
        path: AppRoutes.auth,
        builder: (context, state) => const AuthEntryScreen(),
      ),
      GoRoute(
        path: AppRoutes.signIn,
        builder: (context, state) => const SignInScreen(),
      ),
      GoRoute(
        path: AppRoutes.signUp,
        builder: (context, state) => const SignUpScreen(),
      ),
      GoRoute(
        path: AppRoutes.forgotPassword,
        builder: (context, state) => ForgotPasswordScreen(
          initialEmail: state.uri.queryParameters['email'] ?? '',
        ),
      ),
      GoRoute(
        path: AppRoutes.home,
        builder: (context, state) => const AuthenticatedHomeScreen(),
      ),
    ],
  );

  ref.onDispose(() {
    authRefresh.dispose();
    router.dispose();
  });
  return router;
});

class _GoRouterRefreshStream extends ChangeNotifier {
  _GoRouterRefreshStream(Stream<Object?> stream) {
    _subscription = stream.asBroadcastStream().listen((_) {
      notifyListeners();
    });
  }

  late final StreamSubscription<Object?> _subscription;

  @override
  void dispose() {
    _subscription.cancel();
    super.dispose();
  }
}
