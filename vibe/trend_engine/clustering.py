"""Semantic Clustering (spec #17)。

把语义相似的表达聚成 Trend Cluster，并归纳 theme / style / emotion / 方向。

例: Cluster #001
    「做她的大地，别做她的天」「爱她就给她大地」「别做她的天空」
    → Theme: Love/Freedom, Style: Literary, Emotion: Restrained, Trend: Rising
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from ..providers.types import TrendCluster
from .embeddings import similarity

_CLUSTER_THRESHOLD = 0.55   # hash-embedding 下的语义邻近阈值


@dataclass
class ClusterResult:
    cluster: TrendCluster
    member_texts: list[str] = field(default_factory=list)


def cluster_records(
    records: list,
    threshold: float = _CLUSTER_THRESHOLD,
) -> list[ClusterResult]:
    """对 TrendRecord（或 Entity）列表做贪心聚类。"""
    clusters: list[ClusterResult] = []

    for rec in records:
        emb = getattr(rec, "embedding", None)
        text = getattr(rec, "content", None) or getattr(rec, "canonical_text", "")
        assigned: Optional[ClusterResult] = None

        if emb:
            for cr in clusters:
                rep = cr.cluster
                # 与簇代表向量比较
                rep_emb = cr._rep_embedding  # type: ignore[attr-defined]
                if rep_emb and similarity(emb, rep_emb) >= threshold:
                    assigned = cr
                    break

        if assigned is None:
            cluster_id = f"cluster-{len(clusters) + 1:03d}"
            emotion = list(getattr(rec, "emotion", []) or [])
            style = list(getattr(rec, "style", []) or [])
            cluster = TrendCluster(
                cluster_id=cluster_id,
                theme=_infer_theme(text, emotion, style),
                style=style,
                emotion=emotion,
                trend_direction="RISING"
                if (getattr(rec, "growth_rate", 0) or 0) > 10 else "STABLE",
                representative_text=text,
                member_ids=[getattr(rec, "id", text[:16])],
            )
            new_cr = ClusterResult(cluster=cluster, member_texts=[text])
            new_cr._rep_embedding = emb  # type: ignore[attr-defined]
            clusters.append(new_cr)
        else:
            assigned.member_texts.append(text)
            mid = getattr(rec, "id", text[:16])
            assigned.cluster.member_ids.append(mid)
            if not assigned.cluster.representative_text:
                assigned.cluster.representative_text = text

    return clusters


def _infer_theme(text: str, emotion: list[str], style: list[str]) -> str:
    """从文本/标签推断 Cluster 主题标签。"""
    theme_rules = [
        (("爱", "心", "情", "她", "他"), "Love & Freedom"),
        (("孤独", "独", "一个人"), "Solitude"),
        (("海", "山", "风", "自然"), "Nature & Escape"),
        (("城市", "夜", "霓虹", "灯"), "Urban Nights"),
        (("生活", "日常", "日子"), "Everyday Life"),
        (("梦", "理想", "自由"), "Dreams & Freedom"),
    ]
    for keywords, theme in theme_rules:
        if any(k in text for k in keywords):
            return theme
    if emotion:
        return f"Emotion: {emotion[0]}"
    return "General"
