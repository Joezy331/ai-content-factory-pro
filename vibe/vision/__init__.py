"""VIBE PHASE 5 — Photo Analysis (spec #9 / #10)。

用户上传照片 → 视觉分析 → PhotoSemanticProfile。

设计:
- 有 AI_API_KEY 时走 LLM Vision (OpenAI 兼容 chat/completions，支持图像输入)。
- 无密钥时走 HeuristicPhotoAnalyzer：根据文件名/提示词 + 图像字节哈希，
  从与 Mock 数据一致的 15 个主题池中推断语义档案，保证 Demo 端到端可跑，
  且「不同照片 → 不同推荐」更接近真实体验。

绝不缓存或外传用户照片；仅保留派生出的语义标签。
"""

from .photo_analyzer import (
    HeuristicPhotoAnalyzer, LLMPhotoAnalyzer, PhotoAnalyzer,
    get_analyzer,
)
from .prompts import VISION_SYSTEM_PROMPT, vision_user_prompt

__all__ = [
    "HeuristicPhotoAnalyzer", "LLMPhotoAnalyzer", "PhotoAnalyzer",
    "get_analyzer", "VISION_SYSTEM_PROMPT", "vision_user_prompt",
]
