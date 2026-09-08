"""TikTok Provider (海外 TikTok，非抖音, spec #5/#6)。

优先接入 TikTok 官方 Research API / 官方授权数据源。
无合法凭证时自动 fallback → MockTikTokProvider，接口不变。
绝不实现绕过平台限制的爬虫 (spec #3)。
"""

from __future__ import annotations

import httpx

from ..config import settings
from ..logging_util import logger
from .base import ProviderError, SocialTrendProvider
from .mock import MockTrendProvider
from .types import (
    Platform, RawExpression, RawHashtag, RawMusic,
    RawSocialPost, TrendQuery,
)


class TikTokProvider(SocialTrendProvider):
    """TikTok 官方 Research API Provider（需申请资格）。

    当前实现：凭证就绪时预留官方 API 调用位；未就绪时自动 fallback Mock。
    """

    name = "tiktok"

    def __init__(self):
        self._fallback: SocialTrendProvider | None = None

    @property
    def is_mock(self) -> bool:
        return (not settings.tiktok_ready) or settings.MOCK_MODE

    def _delegate(self) -> SocialTrendProvider:
        if settings.MOCK_MODE or not settings.tiktok_ready:
            if self._fallback is None:
                self._fallback = MockTrendProvider(Platform.TIKTOK, "mock-tiktok")
            return self._fallback
        return self  # 真实调用位（PHASE 9 接入官方 Research API）

    async def search_posts(self, query: TrendQuery) -> list[RawSocialPost]:
        delegate = self._delegate()
        if delegate is not self:
            return await delegate.search_posts(query)
        try:
            # TODO(PHASE 9): TikTok Research API — query/endpoint 调用位
            raise ProviderError(self.name, "TikTok Research API not yet integrated")
        except ProviderError:
            raise
        except Exception as exc:  # noqa: BLE001
            raise ProviderError(self.name, str(exc)) from exc

    async def search_expressions(self, query: TrendQuery) -> list[RawExpression]:
        delegate = self._delegate()
        if delegate is not self:
            return await delegate.search_expressions(query)
        raise ProviderError(self.name, "TikTok Research API not yet integrated")

    async def search_music(self, query: TrendQuery) -> list[RawMusic]:
        delegate = self._delegate()
        if delegate is not self:
            return await delegate.search_music(query)
        raise ProviderError(self.name, "TikTok Research API not yet integrated")

    async def search_hashtags(self, query: TrendQuery) -> list[RawHashtag]:
        delegate = self._delegate()
        if delegate is not self:
            return await delegate.search_hashtags(query)
        raise ProviderError(self.name, "TikTok Research API not yet integrated")
