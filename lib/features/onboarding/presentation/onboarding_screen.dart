import 'package:flutter/material.dart';
import 'package:flutter_animate/flutter_animate.dart';

import '../../../core/theme/app_colors.dart';
import '../../../core/widgets/spend_wise_brand.dart';
import '../domain/onboarding_page_data.dart';
import 'widgets/onboarding_illustration.dart';

class OnboardingScreen extends StatefulWidget {
  const OnboardingScreen({super.key, required this.onComplete});

  final Future<void> Function() onComplete;

  @override
  State<OnboardingScreen> createState() => _OnboardingScreenState();
}

class _OnboardingScreenState extends State<OnboardingScreen> {
  final PageController _pageController = PageController();

  int _currentPage = 0;
  bool _isCompleting = false;

  bool get _isLastPage => _currentPage == onboardingPages.length - 1;

  @override
  void dispose() {
    _pageController.dispose();
    super.dispose();
  }

  Future<void> _finishOnboarding() async {
    if (_isCompleting) return;

    setState(() => _isCompleting = true);
    await widget.onComplete();

    if (mounted) {
      setState(() => _isCompleting = false);
    }
  }

  Future<void> _goNext() async {
    if (_isLastPage) {
      await _finishOnboarding();
      return;
    }

    await _pageController.nextPage(
      duration: const Duration(milliseconds: 420),
      curve: Curves.easeOutCubic,
    );
  }

  Future<void> _goBack() async {
    if (_currentPage == 0) return;

    await _pageController.previousPage(
      duration: const Duration(milliseconds: 380),
      curve: Curves.easeOutCubic,
    );
  }

  @override
  Widget build(BuildContext context) {
    final currentData = onboardingPages[_currentPage];

    return Scaffold(
      body: Stack(
        fit: StackFit.expand,
        children: [
          const ColoredBox(color: AppColors.canvas),
          AnimatedPositioned(
            duration: const Duration(milliseconds: 500),
            curve: Curves.easeOutCubic,
            top: -90,
            right: _currentPage.isEven ? -65 : -25,
            child: AnimatedContainer(
              duration: const Duration(milliseconds: 500),
              width: 230,
              height: 230,
              decoration: BoxDecoration(
                shape: BoxShape.circle,
                color: currentData.accent.withValues(alpha: 0.08),
              ),
            ),
          ),
          SafeArea(
            child: Column(
              children: [
                Padding(
                  padding: const EdgeInsets.fromLTRB(22, 12, 14, 4),
                  child: Row(
                    children: [
                      const SpendWiseBrand(markSize: 38),
                      const Spacer(),
                      AnimatedOpacity(
                        opacity: _isLastPage ? 0 : 1,
                        duration: const Duration(milliseconds: 220),
                        child: IgnorePointer(
                          ignoring: _isLastPage,
                          child: TextButton(
                            onPressed: _finishOnboarding,
                            style: TextButton.styleFrom(
                              foregroundColor: AppColors.mutedInk,
                              padding: const EdgeInsets.symmetric(
                                horizontal: 14,
                                vertical: 10,
                              ),
                            ),
                            child: const Text('Skip'),
                          ),
                        ),
                      ),
                    ],
                  ),
                ),
                Expanded(
                  child: PageView.builder(
                    controller: _pageController,
                    itemCount: onboardingPages.length,
                    onPageChanged: (page) {
                      setState(() => _currentPage = page);
                    },
                    itemBuilder: (context, index) => _OnboardingPage(
                      data: onboardingPages[index],
                      isActive: index == _currentPage,
                    ),
                  ),
                ),
                _BottomNavigation(
                  currentPage: _currentPage,
                  pageCount: onboardingPages.length,
                  accent: currentData.accent,
                  isCompleting: _isCompleting,
                  onBack: _goBack,
                  onNext: _goNext,
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class _OnboardingPage extends StatelessWidget {
  const _OnboardingPage({required this.data, required this.isActive});

  final OnboardingPageData data;
  final bool isActive;

  @override
  Widget build(BuildContext context) {
    return LayoutBuilder(
      builder: (context, constraints) {
        final illustrationHeight = (constraints.maxHeight * 0.5).clamp(
          230.0,
          320.0,
        );

        return SingleChildScrollView(
          physics: const BouncingScrollPhysics(),
          padding: const EdgeInsets.fromLTRB(22, 12, 22, 18),
          child: Center(
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 560),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  SizedBox(
                    height: illustrationHeight,
                    width: double.infinity,
                    child: OnboardingIllustration(
                      data: data,
                      isActive: isActive,
                    ),
                  ),
                  const SizedBox(height: 24),
                  Container(
                        padding: const EdgeInsets.symmetric(
                          horizontal: 11,
                          vertical: 6,
                        ),
                        decoration: BoxDecoration(
                          color: data.accent.withValues(alpha: 0.1),
                          borderRadius: BorderRadius.circular(99),
                        ),
                        child: Text(
                          data.eyebrow,
                          style: TextStyle(
                            color: data.accent,
                            fontSize: 10,
                            fontWeight: FontWeight.w800,
                            letterSpacing: 1.1,
                          ),
                        ),
                      )
                      .animate(target: isActive ? 1 : 0)
                      .fadeIn(delay: 90.ms)
                      .slideX(begin: -0.08, end: 0),
                  const SizedBox(height: 13),
                  Text(
                        data.title,
                        style: Theme.of(context).textTheme.headlineMedium,
                      )
                      .animate(target: isActive ? 1 : 0)
                      .fadeIn(delay: 140.ms)
                      .slideY(begin: 0.12, end: 0),
                  const SizedBox(height: 10),
                  Text(
                    data.description,
                    style: Theme.of(context).textTheme.bodyLarge,
                  ).animate(target: isActive ? 1 : 0).fadeIn(delay: 190.ms),
                  const SizedBox(height: 17),
                  Wrap(
                    spacing: 9,
                    runSpacing: 8,
                    children: data.highlights
                        .map(
                          (highlight) => _HighlightChip(
                            label: highlight,
                            accent: data.accent,
                          ),
                        )
                        .toList(),
                  ).animate(target: isActive ? 1 : 0).fadeIn(delay: 240.ms),
                ],
              ),
            ),
          ),
        );
      },
    );
  }
}

class _HighlightChip extends StatelessWidget {
  const _HighlightChip({required this.label, required this.accent});

  final String label;
  final Color accent;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 11, vertical: 7),
      decoration: BoxDecoration(
        color: AppColors.white,
        borderRadius: BorderRadius.circular(99),
        border: Border.all(color: AppColors.ink.withValues(alpha: 0.07)),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(Icons.check_circle_rounded, size: 15, color: accent),
          const SizedBox(width: 6),
          Text(
            label,
            style: const TextStyle(
              color: AppColors.ink,
              fontSize: 11,
              fontWeight: FontWeight.w700,
            ),
          ),
        ],
      ),
    );
  }
}

class _BottomNavigation extends StatelessWidget {
  const _BottomNavigation({
    required this.currentPage,
    required this.pageCount,
    required this.accent,
    required this.isCompleting,
    required this.onBack,
    required this.onNext,
  });

  final int currentPage;
  final int pageCount;
  final Color accent;
  final bool isCompleting;
  final VoidCallback onBack;
  final VoidCallback onNext;

  @override
  Widget build(BuildContext context) {
    final isLastPage = currentPage == pageCount - 1;

    return Container(
      padding: const EdgeInsets.fromLTRB(18, 11, 18, 16),
      decoration: BoxDecoration(
        color: AppColors.canvas.withValues(alpha: 0.96),
        border: Border(
          top: BorderSide(color: AppColors.ink.withValues(alpha: 0.05)),
        ),
      ),
      child: Row(
        children: [
          AnimatedSwitcher(
            duration: const Duration(milliseconds: 220),
            child: currentPage == 0
                ? const SizedBox(width: 46, key: ValueKey('back-space'))
                : IconButton.filledTonal(
                    key: const ValueKey('back-button'),
                    tooltip: 'Previous page',
                    onPressed: onBack,
                    style: IconButton.styleFrom(
                      foregroundColor: AppColors.ink,
                      backgroundColor: AppColors.lavender,
                    ),
                    icon: const Icon(Icons.arrow_back_rounded),
                  ),
          ),
          const SizedBox(width: 14),
          Expanded(
            child: Row(
              children: List.generate(
                pageCount,
                (index) => AnimatedContainer(
                  duration: const Duration(milliseconds: 280),
                  curve: Curves.easeOutCubic,
                  width: index == currentPage ? 26 : 8,
                  height: 8,
                  margin: const EdgeInsets.only(right: 7),
                  decoration: BoxDecoration(
                    color: index == currentPage
                        ? accent
                        : AppColors.ink.withValues(alpha: 0.12),
                    borderRadius: BorderRadius.circular(99),
                  ),
                ),
              ),
            ),
          ),
          SizedBox(
            width: isLastPage ? 172 : 122,
            child: FilledButton(
              key: const ValueKey('onboarding-next-button'),
              onPressed: isCompleting ? null : onNext,
              style: FilledButton.styleFrom(
                backgroundColor: isLastPage ? AppColors.violet : AppColors.ink,
                disabledBackgroundColor: AppColors.ink.withValues(alpha: 0.5),
                padding: const EdgeInsets.symmetric(horizontal: 12),
              ),
              child: AnimatedSwitcher(
                duration: const Duration(milliseconds: 220),
                child: isCompleting
                    ? const SizedBox.square(
                        key: ValueKey('progress'),
                        dimension: 20,
                        child: CircularProgressIndicator(
                          strokeWidth: 2.5,
                          color: AppColors.white,
                        ),
                      )
                    : Row(
                        key: ValueKey(isLastPage),
                        mainAxisAlignment: MainAxisAlignment.center,
                        children: [
                          Text(isLastPage ? 'Get started' : 'Next'),
                          const SizedBox(width: 7),
                          const Icon(Icons.arrow_forward_rounded, size: 19),
                        ],
                      ),
              ),
            ),
          ),
        ],
      ),
    );
  }
}
