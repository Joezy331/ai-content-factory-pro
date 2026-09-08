"""Expression Normalizer (spec #15)。

统一处理：大小写 / 空格 / 标点 / Emoji / 重复文本 / URL / 平台特殊字符。
「做她的大地，别做她的天」与「做她的大地 别做她的天」→ 同一实体。
"""

from __future__ import annotations

import re
import unicodedata

_EMOJI_RE = re.compile(
    "["
    "\U0001F300-\U0001FAFF"   # 符号与象形
    "\U00002600-\U000027BF"   # 杂项符号
    "\U0001F000-\U0001F02F"   # 麻将牌
    "\U0000FE00-\U0000FE0F"   # 变体选择符
    "\U00002190-\U000021FF"   # 箭头
    "]+",
    flags=re.UNICODE,
)
_URL_RE = re.compile(r"https?://\S+|www\.\S+")
_SPACES_RE = re.compile(r"\s+")
_PUNCT_CHARS = "，。！？、；：\"'（）《》【】,!?;:()<>[]{}\\`~@#$%^&*_+=|/·—-…"
_PUNCT_RE = re.compile("[" + re.escape(_PUNCT_CHARS) + "]")
_REPEATED_CHAR_RE = re.compile(r"(.)\1{2,}")          # 重复3次以上字符
_PLATFORM_MARKS_RE = re.compile(r"(?:#\w+|@[\w.\-]+)")


def normalize(text: str) -> str:
    """归一化为匹配键（不改变原文存储）。"""
    if not text:
        return ""
    result = unicodedata.normalize("NFKC", text)
    result = result.lower()
    result = _URL_RE.sub("", result)
    result = _PLATFORM_MARKS_RE.sub("", result)        # 去 hashtag/@提及
    result = _EMOJI_RE.sub("", result)
    result = _PUNCT_RE.sub("", result)
    result = _REPEATED_CHAR_RE.sub(r"\1\1", result)    # 压缩重复
    result = _SPACES_RE.sub("", result)
    return result.strip()


def display_clean(text: str) -> str:
    """展示层清理：只去 URL / 多余空白，保留标点与语气。"""
    result = _URL_RE.sub("", text)
    result = _SPACES_RE.sub(" ", result)
    return result.strip()
