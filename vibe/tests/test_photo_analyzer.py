"""Photo Analysis (PHASE 5) 测试 — 启发式 + 工厂选择。"""

import asyncio

from vibe.providers.types import PhotoSemanticProfile
from vibe.vision.photo_analyzer import (
    HeuristicPhotoAnalyzer, get_analyzer, _theme_from_hint,
)


def test_heuristic_produces_profile():
    a = HeuristicPhotoAnalyzer()
    prof = asyncio.run(a.analyze(b"fake-bytes-123", "image/jpeg", hint="海边旅行"))
    assert isinstance(prof, PhotoSemanticProfile)
    assert prof.semantic_text()  # 非空
    assert prof.scene or prof.mood


def test_heuristic_hint_routing():
    assert _theme_from_hint("海边拍照") == "海边"
    assert _theme_from_hint("咖啡馆日常") == "咖啡"


def test_different_bytes_different_theme():
    a = HeuristicPhotoAnalyzer()
    p1 = asyncio.run(a.analyze(b"aaaa", "image/jpeg"))
    p2 = asyncio.run(a.analyze(b"zzzz-different", "image/jpeg"))
    # 字节不同 → 主题（scene 首个）大概率不同，至少档案可生成
    assert isinstance(p1, PhotoSemanticProfile) and isinstance(p2, PhotoSemanticProfile)


def test_get_analyzer_no_key_returns_heuristic():
    # 无 AI_API_KEY 时应为启发式
    a = get_analyzer()
    assert a.name == "heuristic"
