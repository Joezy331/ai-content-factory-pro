"""Music Providers — Spotify / AppleMusic / Mock (spec #2, #19)。

只使用合法音乐 metadata provider；歌词遵守版权要求 (spec #14)：
不抓取/存储/批量展示完整歌词，只推荐 Song + Artist + Mood + Trend Score。
"""

from __future__ import annotations

from ..config import settings
from .base import MusicProvider, ProviderError
from .mock import MockMusicProvider
from .types import RawMusic, TrendQuery


class SpotifyProvider(MusicProvider):
    name = "spotify"

    def __init__(self):
        self._fallback = MockMusicProvider()

    @property
    def is_mock(self) -> bool:
        return (not settings.spotify_ready) or settings.MOCK_MODE

    async def search_music(self, query: TrendQuery) -> list[RawMusic]:
        if settings.MOCK_MODE or not settings.spotify_ready:
            return await self._fallback.search_music(query)
        # TODO(PHASE 9): Spotify Web API /search 调用位
        raise ProviderError(self.name, "Spotify Web API not yet integrated")


class AppleMusicProvider(MusicProvider):
    name = "apple-music"

    def __init__(self):
        self._fallback = MockMusicProvider()

    @property
    def is_mock(self) -> bool:
        return (not settings.APPLE_MUSIC_TOKEN) or settings.MOCK_MODE

    async def search_music(self, query: TrendQuery) -> list[RawMusic]:
        if settings.MOCK_MODE or not settings.APPLE_MUSIC_TOKEN:
            return await self._fallback.search_music(query)
        raise ProviderError(self.name, "Apple Music API not yet integrated")
