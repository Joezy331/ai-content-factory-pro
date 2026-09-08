"""Trend Lifecycle (spec #22)。

EMERGING → RISING → HOT → PEAK → COOLING → EXPIRED

状态由 heat / growth / trend_score / age 计算，规则集中在引擎层，
绝不写死在 UI。
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from ..providers.types import TrendRecord, TrendStatus


def compute_status(
    *,
    heat: float,
    growth: float,
    trend_score: float,
    age_days: Optional[float] = None,
    last_seen: Optional[datetime] = None,
) -> TrendStatus:
    if last_seen is not None:
        age_days = (datetime.utcnow() - last_seen).total_seconds() / 86400
    if age_days is None:
        age_days = 1.0  # 未知按新处理

    # EXPIRED: 长期无更新且已冷却
    if age_days > 14 and growth < -10:
        return TrendStatus.EXPIRED

    # COOLING: 明显负增长
    if growth < -15 and heat < 70:
        return TrendStatus.COOLING
    if growth < -30:
        return TrendStatus.COOLING

    # PEAK: 超高热度 + 增长趋停
    if heat >= 85 and -5 <= growth <= 15:
        return TrendStatus.PEAK

    # HOT: 高热度 + 正增长
    if heat >= 75 and growth > 15:
        return TrendStatus.HOT
    if heat >= 85:
        return TrendStatus.HOT

    # RISING: 中等热度 + 强增长
    if growth >= 40:
        return TrendStatus.RISING
    if heat >= 55 and growth > 5:
        return TrendStatus.RISING

    # EMERGING: 新出现，热度尚未验证
    return TrendStatus.EMERGING


def update_record_status(record: TrendRecord) -> TrendRecord:
    record.trend_status = compute_status(
        heat=record.heat_score,
        growth=record.growth_rate,
        trend_score=record.trend_score,
        last_seen=record.last_seen,
    )
    return record


LIFECYCLE_ORDER = [
    TrendStatus.EMERGING, TrendStatus.RISING, TrendStatus.HOT,
    TrendStatus.PEAK, TrendStatus.COOLING, TrendStatus.EXPIRED,
]
