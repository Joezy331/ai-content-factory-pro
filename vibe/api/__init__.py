"""VIBE PHASE 7 — API 路由 (spec #32 / #33 / #35 / #36 / #37 / #39 / #40)。

所有 VIBE 端点挂在 /api 下，作为独立 APIRouter 挂入主 app，
不改动既有 7 个 Agent 路由。
"""

from .routes import router

__all__ = ["router"]
