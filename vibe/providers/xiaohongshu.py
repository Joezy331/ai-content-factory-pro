"""Xiaohongshu Provider (spec #7)。

支持 Official API / Licensed Provider / Mock。无合法凭证自动 Mock。
"""

from __future__ import annotations

from ..config import settings
from .base import ProviderError, SocialTrendProvider
from .mock import MockTrendProvider
from .types import (
    Platform, RawExpression, RawHashtag, RawMusic,
    RawSocialPost, TrendQuery,
)


class XiaohongshuProvider(SocialTrendProvider):
    name = "xiaohongshu"

    def __init__(self):
        self._fallback: SocialTrendProvider | None = None

    @property
    def is_mock(self) -> bool:
        return (not settings.xhs_ready) or settings.MOCK_MODE

    def _delegate(self) -> SocialTrendProvider:
        if settings.MOCK_MODE or not settings.xhs_ready:
            if self._fallback is None:
                self._fallback = MockTrendProvider(
                    Platform.XIAOHONGSHU, "mock-xiaohongshu"
                )
            return self._fallback
        return self

    async def search_posts(self, query: TrendQuery) -> list[RawSocialPost]:
        delegate = self._delegate()
        if delegate is not self:
            return await delegate.search_posts(query)
        # TODO(PHASE 9): XHS 官方开放能力 / 合法授权数据供应商调用位
        raise ProviderError(self.name, "XHS API not yet integrated")

    async def search_expressions(self, query: TrendQuery) -> list[RawExpression]:
        delegate = self._delegate()
        if delegate is not self:
            return await delegate.search_expressions(query)
        raise ProviderError(self.name, "XHS API not yet integrated")

    async def search_music(self, query: TrendQuery) -> list[RawMusic]:
        delegate = self._delegate()
        if delegate is not self:
            return await delegate.search_music(query)
        raise ProviderError(self.name, "XHS API not yet integrated")

    async def search_hashtags(self, query: TrendQuery) -> list[RawHashtag]:
        delegate = self._delegate()
        if delegate is not self:
            return await delegate.search_hashtags(query)
        raise ProviderError(self.name, "XHS API not yet integrated")
