"""Trend Pipeline / Scoring / Clustering 测试。"""

from vibe.trend_engine.pipeline import build_trend_records, refresh_trends
from vibe.trend_engine.scoring import compute_trend_score, score_engagement
from vibe.providers.types import TrendStatus


def test_build_trend_records_non_empty():
    records = build_trend_records()
    assert len(records) > 0
    # 评分应在 0-100
    for r in records:
        assert 0 <= r.trend_score <= 100
        assert r.trend_status in TrendStatus


def test_trend_score_weights_sum():
    # 全维度给出时，结果应接近加权平均且不超过 100
    score = compute_trend_score(heat=80, growth=60, engagement=70,
                                freshness=90, cross_platform=100, consistency=80)
    assert 0 <= score <= 100
    # 缺失维度应自动归一化（仍返回合理值）
    partial = compute_trend_score(heat=80)
    assert 0 <= partial <= 100


def test_cluster_ids_assigned():
    records = build_trend_records()
    clustered = [r for r in records if r.cluster_id]
    assert len(clustered) > 0


def test_refresh_trends_store(store):
    stats = refresh_trends(store)
    assert stats["trends"] > 0
    assert stats["music"] > 0
    assert stats["hashtags"] > 0
    assert stats["snapshots"] > 0
