"""Mock 数据源 — 零 API Key 完整可运行 (spec #32)。

MockProvider 从本地 Mock 数据集中检索，数据形态与真实 Provider 完全一致。
数据标记为 SourceStatus.DEMO（Demo Trend），绝不冒充实时数据 (spec #3)。
"""

from __future__ import annotations

import hashlib
import random
from datetime import datetime, timedelta

from ..mock_data.seed import (
    MOCK_EXPRESSIONS,
    MOCK_HASHTAGS,
    MOCK_MUSIC,
)
from .base import SocialTrendProvider
from .types import (
    Engagement,
    ExpressionType,
    Platform,
    RawExpression,
    RawHashtag,
    RawMusic,
    RawSocialPost,
    TrendQuery,
)


def _stable_seed(text: str) -> random.Random:
    """同一文本 → 稳定随机序列（保证 mock 数据可复现）。"""
    digest = hashlib.md5(text.encode("utf-8")).hexdigest()
    return random.Random(int(digest[:8], 16))


def _match(query: TrendQuery, *text_fields: str) -> bool:
    """判断 mock 条目是否与 query 相关（关键词/情绪/风格/场景 任一命中）。"""
    haystack = " ".join(f for f in text_fields if f).lower()
    terms = [
        *query.keywords, *query.emotions, *query.styles,
        *query.scenes, *query.content_types,
    ]
    if not terms:
        return True
    return any(t.lower() in haystack for t in terms)


class MockTrendProvider(SocialTrendProvider):
    """通用 Mock Provider — 可伪装为任一平台实例。"""

    def __init__(self, platform: Platform, name: str):
        self.platform = platform
        self.name = name

    @property
    def is_mock(self) -> bool:
        return True

    def _platform_expressions(self) -> list[dict]:
        return [
            e for e in MOCK_EXPRESSIONS if self.platform.value in e["platforms"]
        ]

    def _platform_music(self) -> list[dict]:
        return [m for m in MOCK_MUSIC if self.platform.value in m["platforms"]]

    async def search_posts(self, query: TrendQuery) -> list[RawSocialPost]:
        results: list[RawSocialPost] = []
        for expr in self._platform_expressions():
            if not _match(query, expr["text"], " ".join(expr["scene"]),
                          " ".join(expr["style"])):
                continue
            rng = _stable_seed(expr["text"] + self.platform.value)
            music = None
            if expr.get("music_hint"):
                m = next((mm for mm in MOCK_MUSIC
                          if mm["title"] == expr["music_hint"]), None)
                if m:
                    music = RawMusic(
                        id=f"mock-music-{m['title']}", title=m["title"],
                        artist=m["artist"], platform=self.platform,
                        mood=m["mood"], genre=m.get("genre"),
                    )
            post = RawSocialPost(
                id=f"mock-post-{self.platform.value}-{abs(hash(expr['text'])) % 10**8}",
                platform=self.platform,
                caption=f"{expr['text']}\n\n{' '.join(expr['hashtags'])}",
                hashtags=list(expr["hashtags"]),
                music=music,
                engagement=Engagement(
                    likes=rng.randint(5_000, 900_000),
                    comments=rng.randint(200, 40_000),
                    shares=rng.randint(100, 60_000),
                    views=rng.randint(100_000, 20_000_000),
                ),
                created_at=datetime.utcnow() - timedelta(days=rng.random() * 14),
                author_id=f"mock-author-{rng.randint(1, 500)}",
            )
            results.append(post)
        return results

    async def search_expressions(self, query: TrendQuery) -> list[RawExpression]:
        results: list[RawExpression] = []
        for expr in self._platform_expressions():
            if not _match(query, expr["text"], " ".join(expr["scene"]),
                          " ".join(expr["style"]), " ".join(expr["emotion"])):
                continue
            rng = _stable_seed(expr["text"] + self.platform.value)
            results.append(RawExpression(
                id=f"mock-expr-{self.platform.value}-{len(results)}",
                platform=self.platform,
                text=expr["text"],
                type=ExpressionType.EXPRESSION,
                engagement=Engagement(
                    likes=rng.randint(3_000, 500_000),
                    comments=rng.randint(100, 20_000),
                ),
                hashtags=list(expr["hashtags"]),
                created_at=datetime.utcnow() - timedelta(days=rng.random() * 10),
            ))
        return results

    async def search_music(self, query: TrendQuery) -> list[RawMusic]:
        results: list[RawMusic] = []
        for m in self._platform_music():
            if not _match(query, m["title"], m["artist"],
                          " ".join(m["mood"]), m.get("genre", "")):
                continue
            rng = _stable_seed(m["title"] + self.platform.value)
            results.append(RawMusic(
                id=f"mock-music-{m['title']}-{self.platform.value}",
                title=m["title"], artist=m["artist"], platform=self.platform,
                mood=list(m["mood"]), genre=m.get("genre"),
                usage_count=rng.randint(10_000, 3_000_000),
            ))
        return results

    async def search_hashtags(self, query: TrendQuery) -> list[RawHashtag]:
        results: list[RawHashtag] = []
        for h in MOCK_HASHTAGS:
            if h["platform"] != self.platform.value:
                continue
            if not _match(query, h["tag"], h.get("category", "")):
                continue
            rng = _stable_seed(h["tag"])
            results.append(RawHashtag(
                id=f"mock-tag-{h['tag']}-{self.platform.value}",
                tag=h["tag"], platform=self.platform,
                heat_score=rng.uniform(40, 98),
                growth_rate=rng.uniform(-20, 120),
                category=h.get("category"),
            ))
        return results


class MockMusicProvider:
    """Mock Music Provider（Spotify 形态）。"""

    name = "mock-music"

    @property
    def is_mock(self) -> bool:
        return True

    async def search_music(self, query: TrendQuery) -> list[RawMusic]:
        results: list[RawMusic] = []
        for m in MOCK_MUSIC:
            if not _match(query, m["title"], m["artist"],
                          " ".join(m["mood"]), m.get("genre", "")):
                continue
            rng = _stable_seed(m["title"])
            results.append(RawMusic(
                id=f"mock-music-{m['title']}",
                title=m["title"], artist=m["artist"],
                platform=Platform.SPOTIFY,
                mood=list(m["mood"]), genre=m.get("genre"),
                usage_count=rng.randint(50_000, 8_000_000),
            ))
        return results
