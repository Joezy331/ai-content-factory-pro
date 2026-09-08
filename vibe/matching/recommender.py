"""Recommendation Engine — Top 5 推荐 (spec #25 / #26 / #27)。

流程:
1. 从 TrendStore 取候选趋势（可按 platform 过滤，按 trend_score 预排序）。
2. 计算每条趋势的 Photo Match Score（含意图契合）。
3. 排除项命中 → 降权/过滤。
4. 综合分 = 0.55 × TrendScore + 0.45 × PhotoMatch，取 Top 5。
5. 为每条匹配最佳 BGM（mood 重叠）与 Top Hashtags。
6. 生成可解释 Reason（场景/情绪/风格契合 + 趋势热度 + 数据源标记）。
"""

from __future__ import annotations

from typing import Optional

from ..database.store import TrendStore, get_store
from ..logging_util import log_event
from ..providers.types import (
    PhotoSemanticProfile, Platform, RecommendationOption, TrendRecord, UserIntent,
)
from .photo_match import photo_match_breakdown

_BLEND_TREND = 0.55
_BLEND_PHOTO = 0.45


def _exclusion_hit(trend: TrendRecord, intent: UserIntent) -> bool:
    if not intent.exclusions:
        return False
    blob = " ".join([trend.content, *trend.emotion, *trend.style]).lower()
    return any(ex and ex.lower() in blob for ex in intent.exclusions)


def _pick_music(
    store: TrendStore, profile: PhotoSemanticProfile, trend: TrendRecord,
    platform: Optional[str],
) -> Optional[dict]:
    """按 mood 重叠选最契合的音乐，回退到热度最高。"""
    music = store.get_music_trends(limit=40)
    if not music:
        return None
    combined_mood = set(profile.mood) | set(trend.emotion)
    best: Optional[dict] = None
    best_score = -1.0
    for m in music:
        if platform and m.get("platform_count") is not None:
            # 不强行过滤，platform 仅作热度参考
            pass
        mood = set(m.get("mood") or [])
        overlap = len(combined_mood & mood) / max(1, len(combined_mood | mood))
        score = overlap * 100 + (m.get("heat_score") or 0) * 0.3
        if score > best_score:
            best_score = score
            best = m
    return best


def _pick_hashtags(store: TrendStore, profile: PhotoSemanticProfile, k: int = 5) -> list[str]:
    tags = store.get_hashtag_trends(limit=60)
    if not tags:
        return []
    context = set(profile.scene) | set(profile.style) | set(profile.visual_keywords)
    scored = []
    for t in tags:
        cat = (t.get("category") or "").lower()
        cat_hit = 1 if any(c and c.lower() in cat for c in context) else 0
        scored.append(((t.get("heat_score") or 0) + cat_hit * 20, t["tag"]))
    scored.sort(key=lambda x: -x[0])
    return [tag for _, tag in scored[:k]]


class RecommendationEngine:
    """推荐引擎。"""

    def __init__(self, store: Optional[TrendStore] = None):
        self.store = store or get_store()

    def recommend(
        self,
        profile: PhotoSemanticProfile,
        intent: Optional[UserIntent] = None,
        platform: Optional[str] = None,
        top_n: int = 5,
    ) -> list[RecommendationOption]:
        intent = intent or UserIntent()
        candidate_platform = Platform(platform) if platform else None

        trends = self.store.get_all_trends(
            type_filter="EXPRESSION", limit=500
        )
        if candidate_platform:
            trends = [t for t in trends if t.platform == candidate_platform]

        # 拆分排除项命中：clean 优先，excluded 重罚后兜底
        clean = [t for t in trends if not _exclusion_hit(t, intent)]
        excluded = [t for t in trends if _exclusion_hit(t, intent)]

        scored: list[tuple[float, TrendRecord]] = []
        for trend in (clean + excluded):
            bd = photo_match_breakdown(profile, trend, intent)
            blend = _BLEND_TREND * trend.trend_score + _BLEND_PHOTO * bd.total
            if trend in excluded:
                blend *= 0.4  # 排除项重罚
            scored.append((blend, trend))
        scored.sort(key=lambda x: -x[0])

        result: list[RecommendationOption] = []
        for blend, trend in scored[:top_n]:
            bd = photo_match_breakdown(profile, trend, intent)
            music = _pick_music(self.store, profile, trend, platform)
            hashtags = _pick_hashtags(self.store, profile)
            reason = self._build_reason(trend, bd, music)
            result.append(RecommendationOption(
                expression_text=trend.content,
                expression_platform=trend.platform.value,
                expression_trend_score=trend.trend_score,
                music_title=music.get("title") if music else None,
                music_artist=music.get("artist") if music else None,
                music_platform=("multi" if (music.get("platform_count") or 0) > 1 else None),
                music_trend_score=round(music.get("heat_score", 0), 1) if music else None,
                hashtags=hashtags,
                photo_match_score=bd.total,
                reason=reason,
                trend_status=trend.trend_status.value,
                source_status=trend.source_status.value,
                cluster_theme=self._cluster_theme(trend),
            ))
        log_event("recommend_done", top_n=len(result), platform=platform or "all")
        return result

    # ---------- helpers ----------

    @staticmethod
    def _cluster_theme(trend: TrendRecord) -> Optional[str]:
        # cluster_id 形如 "cluster:电影感" (由 clustering 生成)，取可读主题
        cid = trend.cluster_id or ""
        if ":" in cid:
            return cid.split(":", 1)[1]
        return None

    @staticmethod
    def _build_reason(
        trend: TrendRecord, bd, music: Optional[dict]
    ) -> str:
        parts = []
        if bd.notes:
            parts.append("；".join(bd.notes))
        parts.append(f"趋势热度 {trend.trend_score}（{trend.trend_status.value}）")
        if music:
            parts.append(f"推荐 BGM《{music['title']}》— {music['artist']}")
        src = {
            "Verified Trend": "平台真实数据",
            "Demo Trend": "示例数据",
            "AI Adapted": "AI 改写",
        }.get(trend.source_status.value, trend.source_status.value)
        parts.append(f"数据源：{src}")
        return "。".join(parts) + "。"


_engine: Optional[RecommendationEngine] = None


def get_recommendation_engine() -> RecommendationEngine:
    global _engine
    if _engine is None:
        _engine = RecommendationEngine()
    return _engine
