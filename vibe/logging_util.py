"""结构化日志 (spec #37) — 记录 request/provider/query/latency/result_count/error/fallback。

绝不记录：API secrets / access tokens / 用户私人图片 / 私密用户数据。
"""

from __future__ import annotations

import logging
import time
import uuid
from contextlib import contextmanager
from typing import Any, Iterator

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("vibe")


def new_request_id() -> str:
    return uuid.uuid4().hex[:12]


@contextmanager
def log_provider_call(provider: str, operation: str, query: str) -> Iterator[dict]:
    """记录单次 provider 调用的 latency / result_count / error / fallback。"""
    info: dict[str, Any] = {"provider": provider, "operation": operation,
                            "query": query[:80], "fallback": False}
    start = time.perf_counter()
    try:
        yield info
    except Exception as exc:  # noqa: BLE001
        info["error"] = str(exc)[:200]
        raise
    finally:
        info["latency_ms"] = round((time.perf_counter() - start) * 1000, 1)
        logger.info("provider_call %s", info)


def log_event(event: str, **fields: Any) -> None:
    safe = {k: v for k, v in fields.items()
            if "key" not in k.lower() and "token" not in k.lower()
            and "secret" not in k.lower()}
    logger.info("%s %s", event, safe)
