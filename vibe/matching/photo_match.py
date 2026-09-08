"""Photo Match Score (spec #22)。

Photo Match Score =
    Scene        × 30%
  + Mood         × 25%
  + Style        × 20%
  + Semantic     × 15%   (profile.semantic_text ↔ trend.content 的向量余弦)
  + Intent Fit   × 10%   (趋势是否符合用户意图：热度偏好/时效/排除项)

每个子项都归一到 0-100，最终加权求和并 clamp 到 [0,100]。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from ..providers.types import PhotoSemanticProfile, TrendRecord, UserIntent
from ..trend_engine.embeddings import text_similarity as similarity

_WEIGHTS = {
    "scene": 0.30,
    "mood": 0.25,
    "style": 0.20,
    "semantic": 0.15,
    "intent": 0.10,
}


def _overlap_ratio(a: list[str], b: list[str]) -> float:
    """集合重叠率：|A∩B| / |A∪B|（Jaccard），空集合返回 0。"""
    if not a or not b:
        return 0.0
    set_a, set_b = set(a), set(b)
    union = set_a | set_b
    if not union:
        return 0.0
    return len(set_a & set_b) / len(union)


def _intent_fit(trend: TrendRecord, intent: UserIntent) -> float:
    """用户意图契合度 0-100。"""
    score = 60.0  # 中性基准
    if intent.popularity == "hot":
        # 越火越契合
        score = trend.trend_score
    elif intent.popularity == "niche":
        # 越小众越契合
        score = max(0.0, 100.0 - trend.trend_score)
    # 时效：想要近期 → RISING/HOT 加分
    if intent.recency == "recent" and trend.trend_status.value in ("RISING", "HOT", "PEAK"):
        score = min(100.0, score + 10)
    # 排除项命中 → 扣分
    blob = " ".join([trend.content, *trend.emotion, *trend.style])
    for ex in intent.exclusions:
        if ex and ex in blob:
            score -= 25
    return max(0.0, min(100.0, score))


@dataclass
class MatchBreakdown:
    """Photo Match 各维度细项（用于 reason 生成与可解释性）。"""

    scene: float = 0.0
    mood: float = 0.0
    style: float = 0.0
    semantic: float = 0.0
    intent: float = 0.0
    total: float = 0.0
    notes: list[str] = field(default_factory=list)


def photo_match_breakdown(
    profile: PhotoSemanticProfile,
    trend: TrendRecord,
    intent: Optional[UserIntent] = None,
) -> MatchBreakdown:
    scene = _overlap_ratio(profile.scene, trend.scene) * 100
    mood = _overlap_ratio(profile.mood, trend.emotion) * 100
    style = _overlap_ratio(profile.style, trend.style) * 100
    semantic = similarity(profile.semantic_text(), trend.content) * 100

    intent_score = _intent_fit(trend, intent or UserIntent())

    notes: list[str] = []
    if scene > 40:
        notes.append(f"场景契合({_top(profile.scene, trend.scene)})")
    if mood > 40:
        notes.append(f"情绪呼应({_top(profile.mood, trend.emotion)})")
    if style > 40:
        notes.append(f"风格一致({_top(profile.style, trend.style)})")
    if semantic > 50:
        notes.append("语义高度相关")

    total = (
        scene * _WEIGHTS["scene"]
        + mood * _WEIGHTS["mood"]
        + style * _WEIGHTS["style"]
        + semantic * _WEIGHTS["semantic"]
        + intent_score * _WEIGHTS["intent"]
    )
    return MatchBreakdown(
        scene=round(scene, 1), mood=round(mood, 1), style=round(style, 1),
        semantic=round(semantic, 1), intent=round(intent_score, 1),
        total=round(min(100.0, total), 1), notes=notes,
    )


def photo_match_score(
    profile: PhotoSemanticProfile,
    trend: TrendRecord,
    intent: Optional[UserIntent] = None,
) -> float:
    return photo_match_breakdown(profile, trend, intent).total


def _top(a: list[str], b: list[str]) -> str:
    common = set(a) & set(b)
    if common:
        return "/".join(list(common)[:2])
    return ""
