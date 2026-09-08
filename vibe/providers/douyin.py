"""Douyin Provider（中国大陆抖音 — 与 TikTok 完全独立, spec #6）。

抖音开放平台能力需企业资质申请；无合法开放接口时继续 Mock。
"""

from __future__ import annotations

from ..config import settings
from .base import ProviderError, SocialTrendProvider
from .mock import MockTrendProvider
from .types import (
    Platform, RawExpression, RawHashtag, RawMusic,
    RawSocialPost, TrendQuery,
)


class DouyinProvider(SocialTrendProvider):
    name = "douyin"

    def __init__(self):
        self._fallback: SocialTrendProvider | None = None

    @property
    def is_mock(self) -> bool:
        return (not settings.douyin_ready) or settings.MOCK_MODE

    def _delegate(self) -> SocialTrendProvider:
        if settings.MOCK_MODE or not settings.douyin_ready:
            if self._fallback is None:
                self._fallback = MockTrendProvider(Platform.DOUYIN, "mock-douyin")
            return self._fallback
        return self

    async def search_posts(self, query: TrendQuery) -> list[RawSocialPost]:
        delegate = self._delegate()
        if delegate is not self:
            return await delegate.search_posts(query)
        # TODO(PHASE 9): 抖音开放平台 API 调用位
        raise ProviderError(self.name, "Douyin open API not yet integrated")

    async def search_expressions(self, query: TrendQuery) -> list[RawExpression]:
        delegate = self._delegate()
        if delegate is not self:
            return await delegate.search_expressions(query)
        raise ProviderError(self.name, "Douyin open API not yet integrated")

    async def search_music(self, query: TrendQuery) -> list[RawMusic]:
        delegate = self._delegate()
        if delegate is not self:
            return await delegate.search_music(query)
        raise ProviderError(self.name, "Douyin open API not yet integrated")

    async def search_hashtags(self, query: TrendQuery) -> list[RawHashtag]:
        delegate = self._delegate()
        if delegate is not self:
            return await delegate.search_hashtags(query)
        raise ProviderError(self.name, "Douyin open API not yet integrated")
