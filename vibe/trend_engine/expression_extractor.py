"""Expression Extractor (spec #13)。

从原始 Caption / Description / Hashtags 中提取「表达本体」，
而不是把整个 Caption 当成热点表达。

示例:
    原始: "今天一个人去了海边\n突然觉得\n做她的大地，别做她的天\n#海边 #旅行"
    提取: "做她的大地，别做她的天"

策略（无 API Key 的规则引擎 + LLM hook）:
1. 按 hashtag / @提及 / URL / 多行结构切分
2. 过滤: 纯标签行、问候语、平台口播套话、过短/过长行
3. 识别金句特征: 引号包裹、比喻句式、对仗结构、转折句式
4. 多行无金句特征时 → 整体作为 CAPTION 类型返回
"""

from __future__ import annotations

import re
from typing import Iterable

from ..providers.types import (
    Engagement, ExpressionType, ExtractedExpression, Platform,
    RawExpression, RawSocialPost,
)

_TAG_RE = re.compile(r"#\w+")
_AT_RE = re.compile(r"@[\w.\-]+")
_URL_RE = re.compile(r"https?://\S+")

# 平台口播/营销套话（不应成为"热点表达"）
_NOISE_PATTERNS = [
    re.compile(p)
    for p in (
        r"^(点赞|关注|收藏|转发|双击|评论区|点击|链接|主页|完整版)",
        r"^(今天|哈喽|大家好|hi|hello|家人们|宝子们|姐妹们)[!,，。~～ ]*$",
        r"(关注我|不迷路|下期再见|我们下期|记得点赞)",
        r"^(抖音|小红书|tiktok)\s*(搜索|找)?",
        r"\?\?+$",          # 纯问号
        r"^[\d\.\s]+$",     # 纯数字
    )
]

# 金句特征
_QUOTE_RE = re.compile(r"[「『\"“].{4,40}[」』\"”]")
_METAPHOR_RE = re.compile(r"(是|像|成为|当作|变成).{2,12}(的|一样|一般)")
_PARALLEL_RE = re.compile(r"(?:(别|不|要|先|再|就)[^，。！？]{2,15}[，,]){2,}")
_TURN_RE = re.compile(r"(突然|后来|其实|原来|直到|才发现|才明白)")

_MIN_LEN, _MAX_LEN = 5, 60


def _split_lines(caption: str) -> list[str]:
    text = _URL_RE.sub(" ", caption)
    for sep in ("\n", "。", "！", "!", "？", "?", "；", ";"):
        text = text.replace(sep, "\n")
    lines = [ln.strip(" \t\r、，,～~. ") for ln in text.split("\n")]
    return [ln for ln in lines if ln]


def _is_noise(line: str) -> bool:
    if _TAG_RE.fullmatch(line) or _AT_RE.fullmatch(line):
        return True
    if not (_MIN_LEN <= len(line) <= _MAX_LEN):
        return True
    return any(p.search(line) for p in _NOISE_PATTERNS)


def _is_golden(line: str) -> bool:
    return bool(
        _QUOTE_RE.search(line)
        or _METAPHOR_RE.search(line)
        or _PARALLEL_RE.search(line)
        or _TURN_RE.search(line)
        or (line.count("，") == 1 and 8 <= len(line) <= 30)
    )


def extract_from_text(
    text: str,
    *,
    platform: Platform | None = None,
    source_post_id: str = "",
    engagement: Engagement | None = None,
    hashtags: Iterable[str] = (),
) -> list[ExtractedExpression]:
    """从单条文本中提取表达。"""
    results: list[ExtractedExpression] = []
    hashtags = list(hashtags)

    lines = _split_lines(text)
    candidates = [ln for ln in lines if not _is_noise(ln)]
    if not candidates:
        return results

    golden = [ln for ln in candidates if _is_golden(ln)]
    if golden:
        for line in golden:
            results.append(ExtractedExpression(
                text=line,
                type=ExpressionType.EXPRESSION,
                source_post_id=source_post_id,
                platform=platform,
                engagement=engagement,
                hashtags=hashtags,
            ))
    else:
        # 无金句特征 → 整体 CAPTION（去掉标签行）
        body = " ".join(candidates)
        if _MIN_LEN <= len(body) <= 120:
            results.append(ExtractedExpression(
                text=body,
                type=ExpressionType.CAPTION,
                source_post_id=source_post_id,
                platform=platform,
                engagement=engagement,
                hashtags=hashtags,
            ))
    return results


def extract_from_posts(posts: list[RawSocialPost]) -> list[ExtractedExpression]:
    """批量: posts → expressions。"""
    out: list[ExtractedExpression] = []
    for post in posts:
        raw_text = "\n".join(
            t for t in (post.caption, post.description) if t
        )
        if not raw_text:
            continue
        out.extend(extract_from_text(
            raw_text,
            platform=post.platform,
            source_post_id=post.id,
            engagement=post.engagement,
            hashtags=post.hashtags,
        ))
    return out


def merge_raw_expressions(
    raws: list[RawExpression],
) -> list[ExtractedExpression]:
    """Provider 直接返回的 RawExpression → ExtractedExpression（已按表达形态）。"""
    return [
        ExtractedExpression(
            text=r.text,
            type=r.type,
            source_post_id=r.source_post_id or r.id,
            platform=r.platform,
            engagement=r.engagement,
            hashtags=r.hashtags,
            source_url=r.source_url,
            music=r.music,
        )
        for r in raws
    ]
