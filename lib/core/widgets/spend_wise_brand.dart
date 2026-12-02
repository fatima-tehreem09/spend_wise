import 'package:flutter/material.dart';

import '../theme/app_colors.dart';

class SpendWiseBrand extends StatelessWidget {
  const SpendWiseBrand({
    super.key,
    this.markSize = 42,
    this.textColor = AppColors.ink,
    this.markColor = AppColors.violet,
    this.showWordmark = true,
  });

  final double markSize;
  final Color textColor;
  final Color markColor;
  final bool showWordmark;

  @override
  Widget build(BuildContext context) {
    return Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        SpendWiseMark(size: markSize, color: markColor),
        if (showWordmark) ...[
          SizedBox(width: markSize * 0.26),
          Text(
            'SpendWise',
            style: TextStyle(
              color: textColor,
              fontSize: markSize * 0.48,
              fontWeight: FontWeight.w800,
              letterSpacing: -0.6,
            ),
          ),
        ],
      ],
    );
  }
}

class SpendWiseMark extends StatelessWidget {
  const SpendWiseMark({
    super.key,
    required this.size,
    this.color = AppColors.violet,
  });

  final double size;
  final Color color;

  @override
  Widget build(BuildContext context) {
    return Semantics(
      label: 'SpendWise logo',
      child: Container(
        width: size,
        height: size,
        decoration: BoxDecoration(
          color: color,
          borderRadius: BorderRadius.circular(size * 0.31),
          boxShadow: [
            BoxShadow(
              color: color.withValues(alpha: 0.28),
              blurRadius: size * 0.48,
              offset: Offset(0, size * 0.18),
            ),
          ],
        ),
        child: Stack(
          alignment: Alignment.center,
          children: [
            Icon(
              Icons.account_balance_wallet_rounded,
              color: AppColors.white,
              size: size * 0.53,
            ),
            Positioned(
              right: size * 0.11,
              top: size * 0.1,
              child: Container(
                width: size * 0.28,
                height: size * 0.28,
                decoration: const BoxDecoration(
                  color: AppColors.amber,
                  shape: BoxShape.circle,
                ),
                child: Icon(
                  Icons.north_east_rounded,
                  size: size * 0.18,
                  color: AppColors.ink,
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
