"""VIBE 全局配置 — 所有密钥仅通过环境变量 / .env.local 注入 (spec #38)。"""

from __future__ import annotations

import os

try:
    from dotenv import load_dotenv

    # 优先加载 .env.local，其次 .env
    if os.path.exists(".env.local"):
        load_dotenv(".env.local", override=True)
    else:
        load_dotenv()
except ImportError:  # pragma: no cover - dotenv 非必需
    pass


def _flag(name: str, default: str = "false") -> bool:
    return os.getenv(name, default).strip().lower() in ("1", "true", "yes", "on")


class Settings:
    """集中读取环境变量，绝不硬编码密钥。"""

    # ---------- 全局 ----------
    MOCK_MODE: bool = _flag("MOCK_MODE")
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./vibe.db")

    # ---------- AI / Vision ----------
    AI_API_KEY: str = os.getenv("AI_API_KEY", "")
    AI_BASE_URL: str = os.getenv("AI_BASE_URL", "")

    # ---------- TikTok (海外) ----------
    TIKTOK_CLIENT_KEY: str = os.getenv("TIKTOK_CLIENT_KEY", "")
    TIKTOK_CLIENT_SECRET: str = os.getenv("TIKTOK_CLIENT_SECRET", "")
    TIKTOK_ACCESS_TOKEN: str = os.getenv("TIKTOK_ACCESS_TOKEN", "")
    TIKTOK_RESEARCH_API_BASE_URL: str = os.getenv(
        "TIKTOK_RESEARCH_API_BASE_URL", "https://open.tiktokapis.com/v2/research"
    )

    # ---------- Douyin (中国大陆，独立于 TikTok, spec #6) ----------
    DOUYIN_API_KEY: str = os.getenv("DOUYIN_API_KEY", "")
    DOUYIN_API_BASE_URL: str = os.getenv("DOUYIN_API_BASE_URL", "")

    # ---------- Xiaohongshu ----------
    XHS_API_KEY: str = os.getenv("XHS_API_KEY", "")
    XHS_API_BASE_URL: str = os.getenv("XHS_API_BASE_URL", "")

    # ---------- Instagram ----------
    INSTAGRAM_ACCESS_TOKEN: str = os.getenv("INSTAGRAM_ACCESS_TOKEN", "")
    INSTAGRAM_APP_ID: str = os.getenv("INSTAGRAM_APP_ID", "")
    INSTAGRAM_APP_SECRET: str = os.getenv("INSTAGRAM_APP_SECRET", "")
    INSTAGRAM_API_BASE_URL: str = os.getenv(
        "INSTAGRAM_API_BASE_URL", "https://graph.instagram.com"
    )

    # ---------- Music ----------
    SPOTIFY_CLIENT_ID: str = os.getenv("SPOTIFY_CLIENT_ID", "")
    SPOTIFY_CLIENT_SECRET: str = os.getenv("SPOTIFY_CLIENT_SECRET", "")
    APPLE_MUSIC_TOKEN: str = os.getenv("APPLE_MUSIC_TOKEN", "")

    # ---------- Cache / Rate Limit ----------
    QUERY_CACHE_TTL_SECONDS: int = int(os.getenv("QUERY_CACHE_TTL_SECONDS", "600"))
    RATE_LIMIT_PER_MINUTE: int = int(os.getenv("RATE_LIMIT_PER_MINUTE", "30"))

    # ---------- 能力探测 ----------
    @property
    def tiktok_ready(self) -> bool:
        return bool(self.TIKTOK_ACCESS_TOKEN or
                    (self.TIKTOK_CLIENT_KEY and self.TIKTOK_CLIENT_SECRET))

    @property
    def douyin_ready(self) -> bool:
        return bool(self.DOUYIN_API_KEY)

    @property
    def xhs_ready(self) -> bool:
        return bool(self.XHS_API_KEY)

    @property
    def instagram_ready(self) -> bool:
        return bool(self.INSTAGRAM_ACCESS_TOKEN)

    @property
    def spotify_ready(self) -> bool:
        return bool(self.SPOTIFY_CLIENT_ID and self.SPOTIFY_CLIENT_SECRET)

    @property
    def vision_ready(self) -> bool:
        return bool(self.AI_API_KEY)


settings = Settings()
