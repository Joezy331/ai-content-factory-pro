"""VIBE PHASE 6 — Matching Engine (spec #22 / #23 / #24 / #25 / #26 / #27)。

把「照片语义档案 + 用户意图」与 Trend Database 中的趋势做匹配，
产出 Top 5 RecommendationOption（Expression + BGM + Hashtags +
PhotoMatchScore + TrendScore + Reason）。
"""

from .photo_match import (
    MatchBreakdown, photo_match_breakdown, photo_match_score,
)
from .recommender import RecommendationEngine, get_recommendation_engine

__all__ = [
    "MatchBreakdown", "photo_match_breakdown", "photo_match_score",
    "RecommendationEngine", "get_recommendation_engine",
]
