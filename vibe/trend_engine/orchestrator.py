"""Social Search Orchestrator (spec #12)。

TrendQuery → asyncio.gather 并发调用全部 Provider → Raw Results。

核心容错 (spec #34):
- 单个 Provider 失败 ≠ 请求失败 → Partial results available
- 全部失败 → fallback Local Trend Database
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from typing import Optional

from ..logging_util import log_event, log_provider_call
from ..providers import get_music_providers, get_social_providers
from ..providers.base import ProviderError
from ..providers.types import (
    RawExpression, RawHashtag, RawMusic, RawSocialPost, TrendQuery,
)


@dataclass
class SearchOutcome:
    """一次编排搜索的完整结果（含部分失败信息）。"""

    posts: list[RawSocialPost] = field(default_factory=list)
    expressions: list[RawExpression] = field(default_factory=list)
    music: list[RawMusic] = field(default_factory=list)
    hashtags: list[RawHashtag] = field(default_factory=list)
    failed_providers: list[str] = field(default_factory=list)
    ok_providers: list[str] = field(default_factory=list)
    used_local_fallback: bool = False

    @property
    def partial(self) -> bool:
        return bool(self.failed_providers) and bool(self.ok_providers)

    def summary(self) -> dict:
        return {
            "posts": len(self.posts),
            "expressions": len(self.expressions),
            "music": len(self.music),
            "hashtags": len(self.hashtags),
            "ok_providers": self.ok_providers,
            "failed_providers": self.failed_providers,
            "used_local_fallback": self.used_local_fallback,
        }


async def orchestrate_search(
    query: TrendQuery,
    platforms: Optional[list[str]] = None,
    include_music: bool = True,
) -> SearchOutcome:
    """并发搜索全部平台，任一失败不影响整体。"""
    social = get_social_providers()
    if platforms:
        social = {k: v for k, v in social.items() if k in platforms}

    tasks = {}
    for name, provider in social.items():
        tasks[f"{name}:posts"] = provider.search_posts(query)
        tasks[f"{name}:expressions"] = provider.search_expressions(query)
        tasks[f"{name}:hashtags"] = provider.search_hashtags(query)
        tasks[f"{name}:music"] = provider.search_music(query)
    if include_music:
        for name, provider in get_music_providers().items():
            tasks[f"{name}:music"] = provider.search_music(query)

    keys = list(tasks.keys())
    results = await asyncio.gather(
        *tasks.values(), return_exceptions=True
    )

    outcome = SearchOutcome()
    for key, result in zip(keys, results):
        provider_name, op = key.split(":", 1)
        if isinstance(result, Exception):
            outcome.failed_providers.append(provider_name)
            log_provider_call(provider_name, op, " ".join(query.keywords)) \
                .__enter__()  # 仅记录语义，真实延迟由 gather 体现
            log_event("provider_failed", provider=provider_name, op=op,
                      error=str(result)[:150])
            continue
        if provider_name not in outcome.ok_providers:
            outcome.ok_providers.append(provider_name)
        if op == "posts":
            outcome.posts.extend(result)
        elif op == "expressions":
            outcome.expressions.extend(result)
        elif op == "hashtags":
            outcome.hashtags.extend(result)
        elif op == "music":
            outcome.music.extend(result)

    # 全部平台失败 → fallback 本地 Trend Database (spec #34)
    if not outcome.ok_providers:
        log_event("all_providers_failed_fallback_local")
        outcome.used_local_fallback = True

    log_event("orchestrate_done", **outcome.summary())
    return outcome
