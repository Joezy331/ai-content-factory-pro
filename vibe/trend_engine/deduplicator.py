"""Deduplicator (spec #16)。

三级去重:
1. Exact Match        — 原文完全一致
2. Normalized Match   — 归一化键一致（标点/空格/emoji 差异）
3. Embedding Sim      — 余弦相似度 > 0.92 视为同一实体

「做她的大地，别做她的天」+「做她的大地别做她的天」→ 合并为一个 entity，
热度（engagement/出现次数）合并累计。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from ..providers.types import (
    Engagement, ExpressionType, Platform, SourceStatus, TrendRecord,
)
from .embeddings import similarity, text_similarity
from .normalizer import normalize

_SIM_THRESHOLD = 0.92


@dataclass
class ExpressionEntity:
    """去重后的 Expression Entity。"""

    canonical_text: str
    normalized: str
    type: ExpressionType
    platforms: set[str] = field(default_factory=set)
    occurrences: int = 1
    total_engagement: Engagement = field(default_factory=Engagement)
    emotion: set[str] = field(default_factory=set)
    style: set[str] = field(default_factory=set)
    scene: set[str] = field(default_factory=set)
    hashtags: set[str] = field(default_factory=set)
    source_status: SourceStatus = SourceStatus.DEMO
    source_url: Optional[str] = None
    embedding: Optional[list[float]] = None


def _merge_engagement(base: Engagement, other: Engagement) -> Engagement:
    for f in ("likes", "comments", "shares", "views"):
        a, b = getattr(base, f), getattr(other, f)
        if a is not None or b is not None:
            setattr(base, f, (a or 0) + (b or 0))
    return base


def deduplicate(
    expressions: list,
    sim_threshold: float = _SIM_THRESHOLD,
) -> list[ExpressionEntity]:
    """输入 ExtractedExpression 列表 → 去重后的 Entity 列表。"""
    entities: list[ExpressionEntity] = []
    exact_index: dict[str, int] = {}   # normalized → entity idx

    for expr in expressions:
        norm = normalize(expr.text)
        if not norm:
            continue

        # 1) Exact / Normalized match
        idx = exact_index.get(norm)
        if idx is not None:
            entity = entities[idx]
            entity.occurrences += 1
            entity.total_engagement = _merge_engagement(
                entity.total_engagement, expr.engagement or Engagement()
            )
            if expr.platform:
                entity.platforms.add(expr.platform.value)
            entity.emotion.update(expr.emotion)
            entity.style.update(expr.style)
            entity.scene.update(expr.scene)
            entity.hashtags.update(expr.hashtags)
            continue

        # 2) Embedding similarity match
        emb = None
        matched_idx: Optional[int] = None
        for i, other in enumerate(entities):
            if other.embedding is not None:
                emb = _embed_of(expr.text)
                if similarity(emb, other.embedding) >= sim_threshold:
                    matched_idx = i
                    break
        if matched_idx is not None:
            entity = entities[matched_idx]
            entity.occurrences += 1
            if expr.platform:
                entity.platforms.add(expr.platform.value)
            exact_index[norm] = matched_idx
            continue

        # 3) New entity
        from .embeddings import embed
        new_emb = embed(expr.text)
        entities.append(ExpressionEntity(
            canonical_text=expr.text.strip(),
            normalized=norm,
            type=expr.type,
            platforms={expr.platform.value} if expr.platform else set(),
            total_engagement=expr.engagement or Engagement(),
            emotion=set(expr.emotion),
            style=set(expr.style),
            scene=set(expr.scene),
            hashtags=set(expr.hashtags),
            source_url=expr.source_url,
            embedding=new_emb,
        ))
        exact_index[norm] = len(entities) - 1

    return entities


def _embed_of(text: str) -> list[float]:
    from .embeddings import embed
    return embed(text)


def entity_to_trend_records(
    entity: ExpressionEntity,
    *,
    heat_score: float,
    growth_rate: float,
    engagement_score: float,
    freshness_score: float,
    cross_platform_score: float,
    consistency_score: float,
    trend_score: float,
    trend_status,
    cluster_id: Optional[str] = None,
) -> list[TrendRecord]:
    """一个 Entity 跨 N 个平台 → N 条 TrendRecord（共享 cluster 与 normalized 键）。"""
    records = []
    for platform in sorted(entity.platforms or ["douyin"]):
        records.append(TrendRecord(
            id=f"{entity.normalized[:24]}|{platform}",
            platform=Platform(platform),
            type=entity.type,
            content=entity.canonical_text,
            normalized_content=entity.normalized,
            heat_score=heat_score,
            growth_rate=growth_rate,
            engagement_score=engagement_score,
            freshness_score=freshness_score,
            cross_platform_score=cross_platform_score,
            consistency_score=consistency_score,
            trend_score=trend_score,
            trend_status=trend_status,
            source_status=entity.source_status,
            emotion=sorted(entity.emotion),
            style=sorted(entity.style),
            scene=sorted(entity.scene),
            cluster_id=cluster_id,
            source_url=entity.source_url,
            embedding=entity.embedding,
        ))
    return records
