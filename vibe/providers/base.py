"""SocialTrendProvider 抽象基类 (spec #2)。

核心原则：Trend Engine 绝不直接依赖 TikTok / XHS / Instagram 的实现细节。
所有平台数据源必须实现本接口，通过 Provider Registry 获取实例。
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from .types import RawExpression, RawHashtag, RawMusic, RawSocialPost, TrendQuery


class SocialTrendProvider(ABC):
    """统一 Social Trend 数据源接口。"""

    name: str = "base"

    @abstractmethod
    async def search_posts(self, query: TrendQuery) -> list[RawSocialPost]:
        """搜索相关帖子（含 caption / engagement / music / hashtags）。"""

    @abstractmethod
    async def search_expressions(self, query: TrendQuery) -> list[RawExpression]:
        """搜索热门表达/文案。"""

    @abstractmethod
    async def search_music(self, query: TrendQuery) -> list[RawMusic]:
        """搜索平台内热门音乐。"""

    @abstractmethod
    async def search_hashtags(self, query: TrendQuery) -> list[RawHashtag]:
        """搜索热门话题标签。"""

    @property
    @abstractmethod
    def is_mock(self) -> bool:
        """当前实例是否为 Mock 数据源（用于 Demo Trend 标记）。"""


class MusicProvider(ABC):
    """音乐元数据 Provider (Spotify / AppleMusic / Mock)。"""

    name: str = "base-music"

    @abstractmethod
    async def search_music(self, query: TrendQuery) -> list[RawMusic]:
        """按 query 搜索音乐元数据。"""

    @property
    @abstractmethod
    def is_mock(self) -> bool:
        """是否 Mock。"""


class ProviderError(Exception):
    """单个 Provider 失败 — 不应导致整个请求失败 (spec #34)。"""

    def __init__(self, provider: str, message: str):
        self.provider = provider
        self.message = message
        super().__init__(f"[{provider}] {message}")
