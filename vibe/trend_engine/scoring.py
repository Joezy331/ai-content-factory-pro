"""Trend Scoring (spec #20) + Growth Rate (spec #21)。

Trend Score =
    Current Heat      × 30%
  + Growth Rate       × 25%
  + Engagement        × 15%
  + Freshness         × 15%
  + Cross-platform    × 10%
  + Consistency       × 5%

缺失维度自动归一化权重（总权重保持 100%）。
"""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Optional

from ..providers.types import Engagement, TrendRecord, TrendStatus
from .lifecycle import compute_status

WEIGHTS = {
    "heat": 0.30,
    "growth": 0.25,
    "engagement": 0.15,
    "freshness": 0.15,
    "cross_platform": 0.10,
    "consistency": 0.05,
}


def score_engagement(engagement: Optional[Engagement]) -> Optional[float]:
    """互动分: log 加权的 likes+comments*3+shares*5 (0-100)。"""
    if engagement is None:
        return None
    likes = engagement.likes or 0
    comments = engagement.comments or 0
    shares = engagement.shares or 0
    views = engagement.views or 0
    if likes + comments + shares == 0:
        return None
    import math
    raw = likes + comments * 3 + shares * 5
    score = min(100.0, math.log10(max(raw, 10)) * 20)
    # 互动率加成
    if views > 0:
        rate = (likes + comments + shares) / views
        score = min(100.0, score + rate * 300)
    return round(score, 1)


def score_freshness(created_at: Optional[datetime]) -> Optional[float]:
    """新鲜度: 14 天线性衰减，>14 天为 0。"""
    if created_at is None:
        return None
    age_days = (datetime.utcnow() - created_at).total_seconds() / 86400
    if age_days < 0:
        age_days = 0
    return round(max(0.0, 100.0 * (1 - age_days / 14)), 1)


def score_cross_platform(platform_count: int) -> float:
    """跨平台扩散: 1 平台=30, 2=60, 3=85, 4+=100。"""
    if platform_count <= 1:
        return 30.0
    if platform_count == 2:
        return 60.0
    if platform_count == 3:
        return 85.0
    return 100.0


def growth_rate(current: Optional[float], previous: Optional[float]) -> Optional[float]:
    """Growth Rate = (Current − Previous) / Previous × 100 (spec #21)。

    例: 昨天 52 → 今天 83 → +59.6%
    """
    if current is None or previous is None or previous <= 0:
        return None
    return round((current - previous) / previous * 100, 1)


def normalize_growth(g: Optional[float]) -> Optional[float]:
    """增长率 → 0-100 分（-50%→0, 0→50, +100%→100, 封顶）。"""
    if g is None:
        return None
    return round(max(0.0, min(100.0, 50.0 + g * 0.5)), 1)


def compute_trend_score(
    heat: Optional[float] = None,
    growth: Optional[float] = None,
    engagement: Optional[float] = None,
    freshness: Optional[float] = None,
    cross_platform: Optional[float] = None,
    consistency: Optional[float] = None,
) -> float:
    """加权 Trend Score，缺失项自动权重归一化。"""
    values = {
        "heat": heat,
        "growth": normalize_growth(growth),
        "engagement": engagement,
        "freshness": freshness,
        "cross_platform": cross_platform,
        "consistency": consistency,
    }
    total_weight = sum(
        WEIGHTS[k] for k, v in values.items() if v is not None
    )
    if total_weight <= 0:
        return 0.0
    score = sum(
        (values[k] or 0) * (WEIGHTS[k] / total_weight)
        for k in values if values[k] is not None
    )
    return round(min(100.0, score), 1)


def build_trend_record(
    *,
    record_id: str,
    platform,
    content: str,
    normalized_content: str,
    expr_type,
    heat: Optional[float],
    growth: Optional[float],
    engagement: Optional[Engagement],
    created_at: Optional[datetime],
    platform_count: int,
    emotion: list[str],
    style: list[str],
    scene: list[str],
    consistency: Optional[float] = None,
    embedding: Optional[list[float]] = None,
    cluster_id: Optional[str] = None,
    source_status=None,
) -> TrendRecord:
    """组装完整的 TrendRecord（含评分与生命周期状态）。"""
    engagement_score = score_engagement(engagement)
    freshness = score_freshness(created_at)
    cross = score_cross_platform(platform_count)
    trend_score = compute_trend_score(
        heat=heat, growth=growth, engagement=engagement_score,
        freshness=freshness, cross_platform=cross,
        consistency=consistency,
    )
    status = compute_status(
        heat=heat or 0, growth=growth or 0,
        trend_score=trend_score, age_days=None,
    )
    return TrendRecord(
        id=record_id,
        platform=platform,
        type=expr_type,
        content=content,
        normalized_content=normalized_content,
        heat_score=heat or 0,
        growth_rate=growth or 0,
        engagement_score=engagement_score or 0,
        freshness_score=freshness or 0,
        cross_platform_score=cross,
        consistency_score=consistency or 0,
        trend_score=trend_score,
        trend_status=status,
        emotion=emotion, style=style, scene=scene,
        cluster_id=cluster_id,
        source_status=source_status,
        first_seen=created_at or datetime.utcnow(),
        last_seen=datetime.utcnow(),
        embedding=embedding,
    )
