"""Matching Engine (PHASE 6) 测试。"""

import asyncio

from vibe.matching import (
    get_recommendation_engine, photo_match_breakdown, photo_match_score,
)
from vibe.providers.types import PhotoSemanticProfile, UserIntent


def test_photo_match_score_range():
    prof = PhotoSemanticProfile(scene=["海边"], mood=["自由"], style=["电影感"])
    trend = type("T", (), {
        "scene": ["海边"], "emotion": ["自由"], "style": ["电影感"],
        "content": "海边自由的风", "trend_score": 80,
        "trend_status": type("S", (), {"value": "HOT"})(),
    })()
    score = photo_match_score(prof, trend)
    assert 0 <= score <= 100
    assert score > 50  # 高度契合应较高


def test_recommendations_top5(store):
    engine = get_recommendation_engine()
    engine.store = store
    prof = PhotoSemanticProfile(scene=["城市"], mood=["清冷"], style=["胶片"])
    opts = engine.recommend(prof, UserIntent(raw="冷感一点"), top_n=5)
    assert 1 <= len(opts) <= 5
    for o in opts:
        assert o.expression_text
        assert 0 <= o.photo_match_score <= 100


def test_exclusion_does_not_crash(store):
    from vibe.matching.recommender import _exclusion_hit
    engine = get_recommendation_engine()
    engine.store = store
    prof = PhotoSemanticProfile()
    # 排除「甜」：推荐仍应返回结果且过程不报错
    opts = engine.recommend(prof, UserIntent(raw="", exclusions=["甜"]), top_n=5)
    assert 1 <= len(opts) <= 5
    # 命中逻辑的单元验证
    hit_trend = type("T", (), {"content": "甜甜的恋爱", "emotion": [], "style": []})()
    assert _exclusion_hit(hit_trend, UserIntent(exclusions=["甜"])) is True
    clean_trend = type("T", (), {"content": "清冷的城市夜", "emotion": [], "style": []})()
    assert _exclusion_hit(clean_trend, UserIntent(exclusions=["甜"])) is False
