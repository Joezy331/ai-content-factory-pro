"""Cross-platform Score (spec #23)。

同一表达在 TikTok / XHS / Instagram 的热度 → 跨平台扩散等级:
Single Platform → Emerging Cross-platform → Multi-platform → Cross-platform Hot
"""

from __future__ import annotations

from ..providers.types import CrossPlatformLevel, Platform


def cross_platform_level(
    platform_scores: dict[Platform, float],
) -> tuple[CrossPlatformLevel, float]:
    """返回 (等级, 跨平台分数 0-100)。"""
    if not platform_scores:
        return CrossPlatformLevel.SINGLE, 0.0

    platforms = [p for p, s in platform_scores.items() if s > 0]
    count = len(platforms)
    avg = sum(platform_scores.values()) / len(platform_scores)

    if count <= 1:
        return CrossPlatformLevel.SINGLE, 30.0
    if count == 2:
        level = (CrossPlatformLevel.EMERGING_CROSS
                 if avg < 70 else CrossPlatformLevel.MULTI)
        return level, 60.0
    # 3+ 平台
    if avg >= 75:
        return CrossPlatformLevel.CROSS_HOT, 100.0
    return CrossPlatformLevel.MULTI, 85.0


def cross_platform_score(platform_count: int, avg_heat: float) -> float:
    """标量版（无平台明细时使用）。"""
    if platform_count <= 1:
        return 30.0
    if platform_count == 2:
        return 60.0
    if platform_count == 3:
        return 85.0 if avg_heat < 75 else 100.0
    return 100.0
