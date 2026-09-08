"""Trend Pipeline (spec #31 refresh 流程)。

Collect → Normalize → Extract → Deduplicate → Score → Snapshot → Database

用于:
- POST /api/trends/refresh（开发阶段 Refresh Trends 按钮）
- scripts/refresh_trends.py（npm run refresh-trends 等价物）
- 服务启动时的自动种子（DB 为空时）
"""

from __future__ import annotations

from datetime import datetime

from ..database.store import TrendStore
from ..logging_util import log_event
from ..mock_data import (
    MOCK_EXPRESSIONS, MOCK_HASHTAGS, MOCK_MUSIC, MOCK_SNAPSHOTS,
    dataset_stats,
)
from ..music.music_resolver import resolve_canonical
from ..providers.types import (
    Engagement, ExpressionType, Platform, SourceStatus, TrendRecord,
)
from .clustering import cluster_records
from .deduplicator import ExpressionEntity, entity_to_trend_records
from .lifecycle import compute_status
from .scoring import (
    compute_trend_score, score_engagement, score_freshness,
)


def _entity_from_seed(expr: dict) -> ExpressionEntity:
    """Mock seed 条目 → ExpressionEntity（复用 dedup 结构）。"""
    from .embeddings import embed
    from .normalizer import normalize
    rng_heat = expr["base_heat"]
    return ExpressionEntity(
        canonical_text=expr["text"],
        normalized=normalize(expr["text"]),
        type=ExpressionType.EXPRESSION,
        platforms=set(expr["platforms"]),
        total_engagement=Engagement(
            likes=int(rng_heat * 800), comments=int(rng_heat * 30),
            shares=int(rng_heat * 20),
        ),
        emotion=set(expr["emotion"]),
        style=set(expr["style"]),
        scene=set(expr["scene"]),
        hashtags=set(expr["hashtags"]),
        source_status=SourceStatus.DEMO,
        embedding=embed(expr["text"]),
    )


def build_trend_records() -> list[TrendRecord]:
    """Mock/采集数据 → 评分后的 TrendRecord 全集。"""
    entities = [_entity_from_seed(e) for e in MOCK_EXPRESSIONS]
    records: list[TrendRecord] = []

    for entity in entities:
        engagement_score = score_engagement(entity.total_engagement) or 50.0
        freshness = 80.0  # seed 数据按近期处理
        cross = _cross_from_platforms(len(entity.platforms))
        growth = _growth_from_seed(entity.canonical_text)
        heat = _heat_from_seed(entity.canonical_text)
        consistency = 60.0
        trend_score = compute_trend_score(
            heat=heat, growth=growth, engagement=engagement_score,
            freshness=freshness, cross_platform=cross,
            consistency=consistency,
        )
        status = compute_status(
            heat=heat, growth=growth, trend_score=trend_score, age_days=1.0,
        )
        records.extend(entity_to_trend_records(
            entity,
            heat_score=heat,
            growth_rate=growth,
            engagement_score=engagement_score,
            freshness_score=freshness,
            cross_platform_score=cross,
            consistency_score=consistency,
            trend_score=trend_score,
            trend_status=status,
        ))

    # 聚类并回写 cluster_id
    clusters = cluster_records(records)
    cluster_map: dict[str, str] = {}
    for cr in clusters:
        for mid in cr.cluster.member_ids:
            cluster_map[mid] = cr.cluster.cluster_id
    for r in records:
        r.cluster_id = cluster_map.get(r.id)

    return records


def _seed_rng(text: str, salt: str = "seed"):
    import hashlib, random  # noqa: PLC0415
    digest = hashlib.md5(f"{salt}:{text}".encode()).hexdigest()
    return random.Random(int(digest[:8], 16))


def _heat_from_seed(text: str) -> float:
    for e in MOCK_EXPRESSIONS:
        if e["text"] == text:
            return e["base_heat"]
    return 50.0


def _growth_from_seed(text: str) -> float:
    for e in MOCK_EXPRESSIONS:
        if e["text"] == text:
            return e["growth_rate"]
    return 10.0


def _cross_from_platforms(count: int) -> float:
    if count <= 1:
        return 30.0
    if count == 2:
        return 60.0
    if count == 3:
        return 85.0
    return 100.0


def refresh_trends(store: TrendStore) -> dict:
    """全量刷新: 采集(Mock/真实) → 评分 → 聚类 → 入库 → 快照。"""
    now = datetime.utcnow()

    # 1) Expressions → TrendRecords
    records = build_trend_records()
    store.upsert_trends(records)

    # 2) Music (canonical 合并后入库)
    canonical_music = resolve_canonical(MOCK_MUSIC)
    store.upsert_music(canonical_music)

    # 3) Hashtags
    store.upsert_hashtags(MOCK_HASHTAGS)

    # 4) 历史快照（支撑 growth 曲线 & Dashboard 时间序列）
    store.insert_snapshots(MOCK_SNAPSHOTS)

    # 5) 当前时刻快照
    current_snapshots = []
    for r in records:
        current_snapshots.append({
            "trend_key": r.id,
            "platform": r.platform.value,
            "type": r.type.value,
            "timestamp": now,
            "heat_score": r.heat_score,
            "usage_count": int(r.heat_score * 100),
            "growth_rate": r.growth_rate,
        })
    store.insert_snapshots(current_snapshots)

    stats = store.counts()
    log_event("refresh_trends_done", **stats)
    return stats


def ensure_seeded(store: TrendStore) -> bool:
    """DB 为空时自动种子（首次启动 / 测试）。返回是否执行了种子。"""
    if store.counts()["trends"] > 0:
        return False
    refresh_trends(store)
    return True
