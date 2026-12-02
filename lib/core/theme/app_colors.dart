import 'package:flutter/material.dart';

abstract final class AppColors {
  static const violet = Color(0xFF6547F5);
  static const deepViolet = Color(0xFF321B72);
  static const mint = Color(0xFF19C8A4);
  static const amber = Color(0xFFFFB547);
  static const coral = Color(0xFFFF6B7A);
  static const ink = Color(0xFF171429);
  static const mutedInk = Color(0xFF69657C);
  static const canvas = Color(0xFFF8F7FC);
  static const white = Color(0xFFFFFFFF);
  static const lavender = Color(0xFFEDE9FF);

  static const splashGradient = LinearGradient(
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
    colors: [Color(0xFF281052), violet, Color(0xFF16A98F)],
    stops: [0, 0.58, 1],
  );
}
