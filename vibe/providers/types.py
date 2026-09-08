"""VIBE 核心数据模型 — 对应 spec 中的 TypeScript interfaces (1:1 映射)。

所有平台 (TikTok / Douyin / XHS / Instagram / Music) 的原始数据
最终都转换为这里的统一结构。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional


class Platform(str, Enum):
    TIKTOK = "tiktok"
    DOUYIN = "douyin"
    XIAOHONGSHU = "xiaohongshu"
    INSTAGRAM = "instagram"
    SPOTIFY = "spotify"
    APPLE_MUSIC = "apple_music"


class ExpressionType(str, Enum):
    EXPRESSION = "EXPRESSION"
    CAPTION = "CAPTION"
    LYRIC_FRAGMENT = "LYRIC_FRAGMENT"
    MEME = "MEME"
    COMMENT = "COMMENT"


class TrendStatus(str, Enum):
    """Trend Lifecycle: EMERGING → RISING → HOT → PEAK → COOLING → EXPIRED"""

    EMERGING = "EMERGING"
    RISING = "RISING"
    HOT = "HOT"
    PEAK = "PEAK"
    COOLING = "COOLING"
    EXPIRED = "EXPIRED"


class SourceStatus(str, Enum):
    """数据来源可信度标记 (spec #41)"""

    VERIFIED = "Verified Trend"      # 来自平台真实 API 数据
    DEMO = "Demo Trend"              # 来自 Mock 数据
    AI_ADAPTED = "AI Adapted"        # AI 改写生成


class CrossPlatformLevel(str, Enum):
    SINGLE = "Single Platform"
    EMERGING_CROSS = "Emerging Cross-platform"
    MULTI = "Multi-platform"
    CROSS_HOT = "Cross-platform Hot"


# ==================== Raw Provider Data ====================


@dataclass
class Engagement:
    likes: Optional[int] = None
    comments: Optional[int] = None
    shares: Optional[int] = None
    views: Optional[int] = None


@dataclass
class RawMusic:
    """音乐原始数据（来自任意 Music Provider）"""

    id: str
    title: str
    artist: str
    platform: Platform
    album: Optional[str] = None
    genre: Optional[str] = None
    mood: list[str] = field(default_factory=list)
    url: Optional[str] = None
    usage_count: Optional[int] = None
    engagement: Optional[Engagement] = None


@dataclass
class RawHashtag:
    id: str
    tag: str
    platform: Platform
    heat_score: Optional[float] = None
    growth_rate: Optional[float] = None
    category: Optional[str] = None


@dataclass
class RawSocialPost:
    """统一 Social Post 结构 — 无论来自 TikTok/Douyin/XHS/Instagram"""

    id: str
    platform: Platform
    url: Optional[str] = None
    caption: Optional[str] = None
    description: Optional[str] = None
    hashtags: list[str] = field(default_factory=list)
    music: Optional[RawMusic] = None
    engagement: Optional[Engagement] = None
    created_at: Optional[datetime] = None
    author_id: Optional[str] = None


@dataclass
class RawExpression:
    """平台原始表达（从 post/评论中抽取前的形态）"""

    id: str
    platform: Platform
    text: str
    type: ExpressionType = ExpressionType.EXPRESSION
    source_post_id: Optional[str] = None
    source_url: Optional[str] = None
    engagement: Optional[Engagement] = None
    created_at: Optional[datetime] = None
    music: Optional[RawMusic] = None
    hashtags: list[str] = field(default_factory=list)


# ==================== Photo Analysis ====================


@dataclass
class PhotoSemanticProfile:
    """照片语义档案 (spec #10)"""

    scene: list[str] = field(default_factory=list)
    subjects: list[str] = field(default_factory=list)
    colors: list[str] = field(default_factory=list)
    lighting: list[str] = field(default_factory=list)
    mood: list[str] = field(default_factory=list)
    style: list[str] = field(default_factory=list)
    activities: list[str] = field(default_factory=list)
    location: list[str] = field(default_factory=list)
    season: Optional[str] = None
    time_of_day: Optional[str] = None
    visual_keywords: list[str] = field(default_factory=list)

    def semantic_text(self) -> str:
        """转换为用于 embedding 的 Photo Semantic Text"""
        parts = [
            *self.scene, *self.subjects, *self.colors, *self.lighting,
            *self.mood, *self.style, *self.activities,
            *self.location, *self.visual_keywords,
        ]
        if self.season:
            parts.append(self.season)
        if self.time_of_day:
            parts.append(self.time_of_day)
        return " ".join(parts)


# ==================== Query & Intent ====================


@dataclass
class UserIntent:
    """用户意图，例如「最近火一点，但不要太俗，冷感一点」"""

    raw: str = ""
    recency: Optional[str] = None       # "recent" / "classic"
    popularity: Optional[str] = None    # "hot" / "niche" / "mid"
    tone: list[str] = field(default_factory=list)      # 冷感 / 治愈 / 热血 ...
    exclusions: list[str] = field(default_factory=list)  # 不要俗 / 不要甜 ...
    content_types: list[str] = field(default_factory=list)


@dataclass
class TrendQuery:
    """Trend Query Generator 的输出 (spec #11)"""

    keywords: list[str] = field(default_factory=list)
    emotions: list[str] = field(default_factory=list)
    styles: list[str] = field(default_factory=list)
    scenes: list[str] = field(default_factory=list)
    content_types: list[str] = field(default_factory=list)
    platform: Optional[Platform] = None

    def to_cache_key(self) -> str:
        return "|".join([
            ",".join(sorted(self.keywords)),
            ",".join(sorted(self.emotions)),
            ",".join(sorted(self.styles)),
            ",".join(sorted(self.scenes)),
            self.platform.value if self.platform else "",
        ])


# ==================== Expression Pipeline ====================


@dataclass
class ExtractedExpression:
    """Expression Extractor 输出 (spec #13)"""

    text: str
    type: ExpressionType
    emotion: list[str] = field(default_factory=list)
    style: list[str] = field(default_factory=list)
    scene: list[str] = field(default_factory=list)
    source_post_id: str = ""
    platform: Optional[Platform] = None
    source_url: Optional[str] = None
    engagement: Optional[Engagement] = None
    music: Optional[RawMusic] = None
    hashtags: list[str] = field(default_factory=list)


@dataclass
class TrendCluster:
    """语义聚类的 Trend Cluster (spec #17)"""

    cluster_id: str
    theme: str = ""
    style: list[str] = field(default_factory=list)
    emotion: list[str] = field(default_factory=list)
    trend_direction: str = "RISING"
    member_ids: list[str] = field(default_factory=list)
    representative_text: str = ""


# ==================== Trend Record (Database) ====================


@dataclass
class TrendRecord:
    """trends 表对应的记录结构 (spec #18)"""

    id: str
    platform: Platform
    type: ExpressionType
    content: str
    normalized_content: str
    heat_score: float = 0.0
    growth_rate: float = 0.0
    engagement_score: float = 0.0
    freshness_score: float = 0.0
    cross_platform_score: float = 0.0
    consistency_score: float = 0.0
    trend_score: float = 0.0
    trend_status: TrendStatus = TrendStatus.EMERGING
    source_status: SourceStatus = SourceStatus.DEMO
    emotion: list[str] = field(default_factory=list)
    style: list[str] = field(default_factory=list)
    scene: list[str] = field(default_factory=list)
    cluster_id: Optional[str] = None
    source_url: Optional[str] = None
    first_seen: Optional[datetime] = None
    last_seen: Optional[datetime] = None
    embedding: Optional[list[float]] = None


# ==================== Matching & Recommendation ====================


@dataclass
class ScoredTrend:
    """Matching Engine 中间产物：Trend + Photo Match Score"""

    trend: TrendRecord
    photo_match_score: float = 0.0
    trend_score: float = 0.0


@dataclass
class RecommendationOption:
    """最终推荐 (spec #27) — Top 5 之一"""

    expression_text: str
    expression_platform: str
    expression_trend_score: float
    music_title: Optional[str] = None
    music_artist: Optional[str] = None
    music_platform: Optional[str] = None
    music_trend_score: Optional[float] = None
    hashtags: list[str] = field(default_factory=list)
    photo_match_score: float = 0.0
    reason: str = ""
    trend_status: str = ""
    source_status: str = ""
    cluster_theme: Optional[str] = None
