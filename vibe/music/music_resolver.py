"""Music Resolver — Canonical Music Entity (spec #19)。

解决「XXX - DJ Version / XXX / XXX Remix」是同一首歌的问题，
避免 Dashboard 重复统计。
"""

from __future__ import annotations

import re

_VERSION_SUFFIXES = [
    r"[-\s]*\(?\s*DJ\s*Version\s*\)?",
    r"[-\s]*\(?\s*Remix(?:ed)?\s*\)?",
    r"[-\s]*\(?\s*(?:Slowed|Sped\s*Up|Accelerated|Nightcore)\s*\)?",
    r"[-\s]*\(?\s*(?:Live|现场版?|演唱会版?)\s*\)?",
    r"[-\s]*\(?\s*(?:Acoustic|吉他版?|钢琴版?)\s*\)?",
    r"[-\s]*\(?\s*(?:Cover|翻唱版?)\s*\)?",
    r"[-\s]*\(?\s*(?:Instrumental|伴奏)\s*\)?",
    r"[-\s]*\(?\s*(?:Official\s*)?(?:Music\s*)?Video\s*\)?",
    r"\s*[-–]\s*.*版.*$",
]
_COMPILED = [re.compile(p, re.IGNORECASE) for p in _VERSION_SUFFIXES]


def canonical_title(title: str) -> str:
    """去除版本后缀 + 规范空白 → Canonical Title。"""
    result = title.strip()
    for pattern in _COMPILED:
        result = pattern.sub("", result)
    result = re.sub(r"\s+", " ", result).strip(" -–—")
    # 中英统一大小写不敏感匹配键
    return result.lower()


def artist_key(artist: str) -> str:
    return re.sub(r"\s+", "", artist).lower()


def resolve_canonical(entries: list[dict]) -> list[dict]:
    """合并同一 canonical entity，保留最高热度与聚合平台。"""
    merged: dict[tuple[str, str], dict] = {}
    for entry in entries:
        key = (canonical_title(entry["title"]), artist_key(entry["artist"]))
        if key not in merged:
            copy = dict(entry)
            copy["canonical_title"] = canonical_title(entry["title"])
            copy["platforms"] = list(entry.get("platforms", []))
            copy["variants"] = [entry["title"]]
            merged[key] = copy
        else:
            base = merged[key]
            base["base_heat"] = max(base.get("base_heat", 0),
                                    entry.get("base_heat", 0))
            base["growth_rate"] = max(base.get("growth_rate", 0),
                                      entry.get("growth_rate", 0))
            for p in entry.get("platforms", []):
                if p not in base["platforms"]:
                    base["platforms"].append(p)
            if entry["title"] not in base["variants"]:
                base["variants"].append(entry["title"])
            for mood in entry.get("mood", []):
                if mood not in base["mood"]:
                    base["mood"].append(mood)
    return list(merged.values())


def is_same_song(title_a: str, title_b: str,
                 artist_a: str = "", artist_b: str = "") -> bool:
    if canonical_title(title_a) != canonical_title(title_b):
        return False
    if artist_a and artist_b:
        return artist_key(artist_a) == artist_key(artist_b)
    return True
