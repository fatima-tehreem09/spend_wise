import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter_animate/flutter_animate.dart';

import '../../../core/theme/app_colors.dart';
import '../../../core/widgets/spend_wise_brand.dart';

class SplashScreen extends StatefulWidget {
  const SplashScreen({
    super.key,
    required this.onFinished,
    this.displayDuration = const Duration(milliseconds: 2400),
  });

  final VoidCallback onFinished;
  final Duration displayDuration;

  @override
  State<SplashScreen> createState() => _SplashScreenState();
}

class _SplashScreenState extends State<SplashScreen> {
  Timer? _timer;

  @override
  void initState() {
    super.initState();
    _timer = Timer(widget.displayDuration, () {
      if (mounted) {
        widget.onFinished();
      }
    });
  }

  @override
  void dispose() {
    _timer?.cancel();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: DecoratedBox(
        decoration: const BoxDecoration(gradient: AppColors.splashGradient),
        child: Stack(
          fit: StackFit.expand,
          children: [
            const Positioned(
                  top: -105,
                  right: -72,
                  child: _SplashOrb(size: 260, opacity: 0.11),
                )
                .animate(
                  onPlay: (controller) => controller.repeat(reverse: true),
                )
                .moveY(begin: -8, end: 22, duration: 2200.ms),
            const Positioned(
                  bottom: -95,
                  left: -88,
                  child: _SplashOrb(size: 250, opacity: 0.09),
                )
                .animate(
                  onPlay: (controller) => controller.repeat(reverse: true),
                )
                .moveX(begin: -12, end: 18, duration: 2600.ms),
            SafeArea(
              child: Padding(
                padding: const EdgeInsets.symmetric(horizontal: 28),
                child: Column(
                  children: [
                    const Spacer(flex: 4),
                    const SpendWiseMark(size: 104, color: Color(0x33FFFFFF))
                        .animate()
                        .fadeIn(duration: 480.ms)
                        .scale(
                          begin: const Offset(0.72, 0.72),
                          duration: 720.ms,
                          curve: Curves.easeOutBack,
                        ),
                    const SizedBox(height: 28),
                    const Text(
                          'SpendWise',
                          textAlign: TextAlign.center,
                          style: TextStyle(
                            color: AppColors.white,
                            fontSize: 40,
                            height: 1,
                            fontWeight: FontWeight.w800,
                            letterSpacing: -1.2,
                          ),
                        )
                        .animate()
                        .fadeIn(delay: 260.ms, duration: 500.ms)
                        .slideY(
                          begin: 0.25,
                          end: 0,
                          curve: Curves.easeOutCubic,
                        ),
                    const SizedBox(height: 12),
                    Text(
                      'Clarity for every money move.',
                      textAlign: TextAlign.center,
                      style: TextStyle(
                        color: AppColors.white.withValues(alpha: 0.82),
                        fontSize: 16,
                        fontWeight: FontWeight.w600,
                        letterSpacing: 0.1,
                      ),
                    ).animate().fadeIn(delay: 520.ms, duration: 500.ms),
                    const Spacer(flex: 5),
                    Column(
                      children: [
                        SizedBox(
                          width: 82,
                          child: ClipRRect(
                            borderRadius: BorderRadius.circular(99),
                            child: LinearProgressIndicator(
                              minHeight: 4,
                              color: AppColors.amber,
                              backgroundColor: AppColors.white.withValues(
                                alpha: 0.18,
                              ),
                            ),
                          ),
                        ),
                        const SizedBox(height: 14),
                        Text(
                          'Preparing your smarter money space',
                          style: TextStyle(
                            color: AppColors.white.withValues(alpha: 0.72),
                            fontSize: 12,
                            fontWeight: FontWeight.w600,
                          ),
                        ),
                      ],
                    ).animate().fadeIn(delay: 760.ms),
                    const SizedBox(height: 30),
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _SplashOrb extends StatelessWidget {
  const _SplashOrb({required this.size, required this.opacity});

  final double size;
  final double opacity;

  @override
  Widget build(BuildContext context) {
    return Container(
      width: size,
      height: size,
      decoration: BoxDecoration(
        shape: BoxShape.circle,
        color: AppColors.white.withValues(alpha: opacity),
        border: Border.all(
          color: AppColors.white.withValues(alpha: opacity + 0.04),
        ),
      ),
    );
  }
}
