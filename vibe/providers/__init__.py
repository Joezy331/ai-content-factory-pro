"""Provider Registry — Trend Engine 只通过这里获取 Provider 实例。"""

from __future__ import annotations

from .base import MusicProvider, ProviderError, SocialTrendProvider
from .douyin import DouyinProvider
from .instagram import InstagramProvider
from .music import SpotifyProvider
from .tiktok import TikTokProvider
from .types import Platform
from .xiaohongshu import XiaohongshuProvider

__all__ = [
    "MusicProvider", "ProviderError", "SocialTrendProvider",
    "get_social_providers", "get_music_providers", "provider_for_platform",
]


def get_social_providers() -> dict[str, SocialTrendProvider]:
    """返回全部 social providers（真实 + Mock fallback 已在内部处理）。"""
    return {
        "tiktok": TikTokProvider(),
        "douyin": DouyinProvider(),
        "xiaohongshu": XiaohongshuProvider(),
        "instagram": InstagramProvider(),
    }


def get_music_providers() -> dict[str, MusicProvider]:
    return {
        "spotify": SpotifyProvider(),
    }


def provider_for_platform(platform: str):
    p = platform.lower()
    mapping = {
        "tiktok": TikTokProvider,
        "douyin": DouyinProvider,
        "xiaohongshu": XiaohongshuProvider,
        "xhs": XiaohongshuProvider,
        "instagram": InstagramProvider,
    }
    cls = mapping.get(p)
    if cls is None:
        raise ProviderError("registry", f"Unknown platform: {platform}")
    return cls()
