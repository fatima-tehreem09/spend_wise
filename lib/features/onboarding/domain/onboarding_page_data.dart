import 'package:flutter/material.dart';

import '../../../core/theme/app_colors.dart';

enum OnboardingVisual { activity, budget, forecast }

class OnboardingPageData {
  const OnboardingPageData({
    required this.eyebrow,
    required this.title,
    required this.description,
    required this.highlights,
    required this.accent,
    required this.secondary,
    required this.visual,
  });

  final String eyebrow;
  final String title;
  final String description;
  final List<String> highlights;
  final Color accent;
  final Color secondary;
  final OnboardingVisual visual;
}

const onboardingPages = [
  OnboardingPageData(
    eyebrow: 'KNOW YOUR FLOW',
    title: 'Every money move, finally in focus.',
    description:
        'Capture income and expenses in seconds, then see exactly where your money goes.',
    highlights: ['Quick entries', 'Clear categories'],
    accent: AppColors.violet,
    secondary: AppColors.coral,
    visual: OnboardingVisual.activity,
  ),
  OnboardingPageData(
    eyebrow: 'PLAN WITH PURPOSE',
    title: 'Budgets that feel like progress.',
    description:
        'Set monthly limits and savings goals while SpendWise keeps the path simple and visible.',
    highlights: ['Budget alerts', 'Savings goals'],
    accent: AppColors.mint,
    secondary: AppColors.amber,
    visual: OnboardingVisual.budget,
  ),
  OnboardingPageData(
    eyebrow: 'LOOK AHEAD',
    title: 'Make the next decision with confidence.',
    description:
        'Understand spending patterns, spot unusual activity, and get clear guidance before a purchase.',
    highlights: ['Smart forecasts', 'Spending advisor'],
    accent: AppColors.amber,
    secondary: AppColors.violet,
    visual: OnboardingVisual.forecast,
  ),
];
