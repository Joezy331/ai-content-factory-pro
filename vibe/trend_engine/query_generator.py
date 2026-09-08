"""Trend Query Generator (spec #11)。

输入: PhotoSemanticProfile + UserIntent (+ Platform)
输出: TrendQuery（keywords / emotions / styles / scenes / contentTypes）

规则引擎实现（零依赖）；settings.vision_ready 时可切换 LLM 生成。
"""

from __future__ import annotations

import re

from ..providers.types import PhotoSemanticProfile, Platform, TrendQuery, UserIntent

# 用户意图关键词映射
_INTENT_PATTERNS = [
    (re.compile(r"火|热|爆|流量"), ("popularity", "hot")),
    (re.compile(r"小众|冷门|不烂大街"), ("popularity", "niche")),
    (re.compile(r"最近|现在|当下|最新"), ("recency", "recent")),
    (re.compile(r"经典|老歌|怀旧"), ("recency", "classic")),
    (re.compile(r"冷感?|清冷|性冷淡|疏离"), ("tone", "冷感")),
    (re.compile(r"治愈|温柔|温暖|软"), ("tone", "温柔")),
    (re.compile(r"热血|燃|励志|上头"), ("tone", "热血")),
    (re.compile(r"文艺|诗意|文学"), ("tone", "文艺")),
    (re.compile(r"高级感?|质感"), ("tone", "高级感")),
    (re.compile(r"搞笑|沙雕|幽默"), ("tone", "搞笑")),
    (re.compile(r"emo|丧|破碎|难过"), ("tone", "emo")),
    (re.compile(r"甜|恋爱|心动"), ("tone", "甜")),
]

_EXCLUSION_PATTERNS = [
    (re.compile(r"不?要?太?俗|不要俗|别太土|不烂大街"), "俗"),
    (re.compile(r"不要太甜|别太甜|不甜"), "甜"),
    (re.compile(r"不要鸡汤|别鸡汤"), "鸡汤"),
]


def parse_intent(raw: str) -> UserIntent:
    """把「最近火一点，但不要太俗，冷感一点」解析为结构化意图。"""
    intent = UserIntent(raw=raw)
    for pattern, (field, value) in _INTENT_PATTERNS:
        if pattern.search(raw):
            if field == "tone":
                intent.tone.append(value)
            else:
                setattr(intent, field, value)
    for pattern, excluded in _EXCLUSION_PATTERNS:
        if pattern.search(raw):
            intent.exclusions.append(excluded)
    return intent


def generate_query(
    profile: PhotoSemanticProfile,
    intent: UserIntent,
    platform: Platform | None = None,
) -> TrendQuery:
    """Photo Semantic Profile + User Intent → TrendQuery。"""
    keywords: list[str] = []
    emotions: list[str] = []
    styles: list[str] = []
    scenes: list[str] = []

    # 1) 语义档案 → 查询维度
    scenes.extend(profile.scene[:4])
    keywords.extend(profile.visual_keywords[:6])
    keywords.extend(profile.location[:2])
    emotions.extend(profile.mood[:3])
    styles.extend(profile.style[:3])
    if profile.time_of_day:
        scenes.append(profile.time_of_day)
    if profile.season:
        scenes.append(profile.season)

    # 2) 用户意图 → 查询维度
    emotions.extend(intent.tone)
    if intent.popularity == "hot":
        keywords.append("热门")
    elif intent.popularity == "niche":
        keywords.append("小众")
    if intent.recency == "recent":
        keywords.append("最新")

    # 3) 排除项 → 用反向风格约束（exclusions 不参与正向匹配，
    #    Matching 阶段对命中排除词的 trend 降权）
    for excluded in intent.exclusions:
        emotions = [e for e in emotions if excluded not in e]

    # 去重保序
    def _uniq(items: list[str]) -> list[str]:
        return list(dict.fromkeys(i for i in items if i))

    return TrendQuery(
        keywords=_uniq(keywords),
        emotions=_uniq(emotions),
        styles=_uniq(styles),
        scenes=_uniq(scenes),
        content_types=["caption", "expression", "music"],
        platform=platform,
    )
