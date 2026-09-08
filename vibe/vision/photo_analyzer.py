"""Photo Analyzer — 把上传照片转成 PhotoSemanticProfile (spec #9 / #10)。

两种实现:
- LLMPhotoAnalyzer: 有 AI_API_KEY 时，调用 OpenAI 兼容的视觉接口（支持 image_url）。
- HeuristicPhotoAnalyzer: 无密钥时，依据文件名/提示词 + 图像字节哈希，
  从 15 个主题池中确定性推断语义档案，保证离线 Demo 可用且「图不同→档不同」。

get_analyzer() 按 settings.vision_ready 自动选择；LLM 失败会自动降级到启发式。
"""

from __future__ import annotations

import base64
import hashlib
import json
import re
from abc import ABC, abstractmethod
from typing import Optional

from ..config import settings
from ..logging_util import log_event
from ..providers.types import PhotoSemanticProfile
from .prompts import VISION_SYSTEM_PROMPT, vision_user_prompt

# 与 mock_data 15 主题对齐 (spec #28)
_THEME_POOLS: dict[str, dict] = {
    "旅行": {"scene": ["旅途", "风景"], "subjects": ["风景", "背包客"], "colors": ["青山绿", "天空蓝"],
             "lighting": ["自然光"], "mood": ["自由", "治愈"], "style": ["电影感", "日系"],
             "activities": ["旅行", "散步"], "location": ["远方"], "season": "夏", "time_of_day": "午后",
             "visual_keywords": ["在路上", "山水", "自由"]},
    "夜景": {"scene": ["城市夜景", "街道"], "subjects": ["城市"], "colors": ["霓虹紫", "深蓝"],
             "lighting": ["霓虹", "暗调"], "mood": ["孤独", "浪漫"], "style": ["胶片", "暗黑"],
             "activities": ["夜游", "拍照"], "location": ["都市"], "season": None, "time_of_day": "夜晚",
             "visual_keywords": ["霓虹", "赛博", "夜色"]},
    "自拍": {"scene": ["室内", "镜前"], "subjects": ["女生", "自拍"], "colors": ["暖白", "裸粉"],
             "lighting": ["柔光"], "mood": ["自信", "慵懒"], "style": ["ins风", "日系"],
             "activities": ["自拍", "打扮"], "location": ["家中"], "season": None, "time_of_day": "午后",
             "visual_keywords": ["氛围感", "素颜感", "少女"]},
    "人像": {"scene": ["棚拍", "户外"], "subjects": ["人物"], "colors": ["莫兰迪", "暖橘"],
             "lighting": ["柔光", "逆光"], "mood": ["温柔", "清冷"], "style": ["胶片", "极简"],
             "activities": ["拍照"], "location": [" studio"], "season": None, "time_of_day": "黄昏",
             "visual_keywords": ["光影", "高级感", "情绪"]},
    "情侣": {"scene": ["街角", "海边"], "subjects": ["情侣"], "colors": ["暖橙", "粉"],
             "lighting": ["夕阳"], "mood": ["浪漫", "甜蜜"], "style": ["日系", "电影感"],
             "activities": ["牵手", "散步"], "location": ["城市"], "season": None, "time_of_day": "黄昏",
             "visual_keywords": ["恋爱", "治愈", "心动"]},
    "日常": {"scene": ["客厅", "厨房"], "subjects": ["生活"], "colors": ["原木色", "米白"],
             "lighting": ["自然光"], "mood": ["慵懒", "治愈"], "style": ["ins风", "极简"],
             "activities": ["发呆", "吃饭"], "location": ["家中"], "season": None, "time_of_day": "午后",
             "visual_keywords": ["生活感", "松弛", "居家"]},
    "穿搭": {"scene": ["街拍", "试衣间"], "subjects": ["女生", "穿搭"], "colors": ["黑白", "大地色"],
             "lighting": ["自然光"], "mood": ["自信", "高级感"], "style": ["极简", "ins风"],
             "activities": ["逛街", "拍照"], "location": ["街头"], "season": None, "time_of_day": "午后",
             "visual_keywords": ["OOTD", "氛围感", "穿搭"]},
    "咖啡": {"scene": ["咖啡馆"], "subjects": ["咖啡", "女生"], "colors": ["焦糖棕", "奶白"],
             "lighting": ["柔光"], "mood": ["慵懒", "治愈"], "style": ["日系", "ins风"],
             "activities": ["喝咖啡", "看书"], "location": ["咖啡馆"], "season": None, "time_of_day": "午后",
             "visual_keywords": ["拿铁", "慢生活", "咖啡时光"]},
    "城市": {"scene": ["街区", "天台"], "subjects": ["城市", "建筑"], "colors": ["水泥灰", "冷蓝"],
             "lighting": ["自然光", "霓虹"], "mood": ["清冷", "自由"], "style": ["极简", "胶片"],
             "activities": ["citywalk", "拍照"], "location": ["都市"], "season": None, "time_of_day": "黄昏",
             "visual_keywords": ["钢筋森林", "citywalk", "都市"]},
    "海边": {"scene": ["海滩", "海岸"], "subjects": ["海", "女生"], "colors": ["海蓝", "奶白"],
             "lighting": ["夕阳", "自然光"], "mood": ["自由", "治愈"], "style": ["日系", "电影感"],
             "activities": ["踏浪", "旅行"], "location": ["海岛"], "season": "夏", "time_of_day": "黄昏",
             "visual_keywords": ["海风", "蓝天", "度假"]},
    "情绪": {"scene": ["窗边", "暗室"], "subjects": ["人物"], "colors": ["灰蓝", "暗调"],
             "lighting": ["暗调", "逆光"], "mood": ["孤独", "emo"], "style": ["胶片", "暗黑"],
             "activities": ["发呆", "听歌"], "location": ["家中"], "season": None, "time_of_day": "夜晚",
             "visual_keywords": ["情绪", "破碎感", "深夜"]},
    "孤独": {"scene": ["空街", "房间"], "subjects": ["独处"], "colors": ["冷灰", "深蓝"],
             "lighting": ["暗调"], "mood": ["孤独", "清冷"], "style": ["胶片", "极简"],
             "activities": ["独处", "思考"], "location": ["都市"], "season": None, "time_of_day": "夜晚",
             "visual_keywords": ["一个人", "清冷", "疏离"]},
    "爱情": {"scene": ["约会", "黄昏"], "subjects": ["情侣"], "colors": ["粉", "暖橙"],
             "lighting": ["夕阳"], "mood": ["浪漫", "甜蜜"], "style": ["日系", "电影感"],
             "activities": ["约会", "牵手"], "location": ["城市"], "season": None, "time_of_day": "黄昏",
             "visual_keywords": ["恋爱", "心动", "甜"]},
    "电影感": {"scene": ["宽幅", "夜色"], "subjects": ["人物", "风景"], "colors": ["青橙", "暗调"],
             "lighting": ["霓虹", "逆光"], "mood": ["浪漫", "清冷"], "style": ["电影感", "胶片"],
             "activities": ["奔跑", "凝视"], "location": ["都市"], "season": None, "time_of_day": "夜晚",
             "visual_keywords": ["运镜", "故事感", "调色"]},
    "胶片": {"scene": ["旧街", "自然"], "subjects": ["生活"], "colors": ["胶片黄", "暖棕"],
             "lighting": ["自然光"], "mood": ["复古", "治愈"], "style": ["胶片", "复古"],
             "activities": ["拍照", "旅行"], "location": ["街头"], "season": None, "time_of_day": "午后",
             "visual_keywords": ["颗粒感", "怀旧", "复古"]},
}
_THEME_NAMES = list(_THEME_POOLS.keys())

# 提示词/文件名 → 主题 关键词（具体主题在前，通用主题在后）
_HINT_MAP = {
    "旅行": ["旅行", "trip", "vlog", "风景", "山水"],
    "夜景": ["夜景", "night", "霓虹", "城市夜"],
    "自拍": ["自拍", "selfie", " mirror", "镜前"],
    "人像": ["人像", "portrait", "写真"],
    "情侣": ["情侣", "cp", "恋爱", "约会", "男朋友", "女朋友"],
    "穿搭": ["穿搭", "ootd", " fashion", "衣服"],
    "咖啡": ["咖啡", "coffee", "拿铁", " cafe"],
    "海边": ["海边", "海", "sea", "沙滩", "岛"],
    "情绪": ["情绪", "emo", "破碎", "深夜"],
    "孤独": ["孤独", "一个人", "独处", "孤单"],
    "爱情": ["爱情", "心动", "喜欢", "甜"],
    "电影感": ["电影感", "cinematic", "运镜"],
    "胶片": ["胶片", "film", "复古", "怀旧"],
    "城市": ["city", "城市", "街道", "天台", "citywalk"],
    "日常": ["日常", "居家", "宅", "生活"],
}


def _theme_from_hint(hint: str) -> Optional[str]:
    low = hint.lower()
    for theme, kws in _HINT_MAP.items():
        if any(k in low for k in kws):
            return theme
    return None


def _theme_from_bytes(data: bytes) -> str:
    """字节哈希 → 确定性主题，使不同照片得到不同档案。"""
    digest = hashlib.sha256(data).digest()
    idx = int.from_bytes(digest[:4], "big") % len(_THEME_NAMES)
    return _THEME_NAMES[idx]


class PhotoAnalyzer(ABC):
    """照片分析器接口。"""

    name: str = "base"

    @abstractmethod
    async def analyze(
        self, data: bytes, mime: str = "image/jpeg", hint: str = ""
    ) -> PhotoSemanticProfile:
        """返回照片语义档案。"""


class HeuristicPhotoAnalyzer(PhotoAnalyzer):
    """离线启发式分析器：提示词优先，否则字节哈希选主题。"""

    name = "heuristic"

    async def analyze(
        self, data: bytes, mime: str = "image/jpeg", hint: str = ""
    ) -> PhotoSemanticProfile:
        theme = _theme_from_hint(hint) or _theme_from_bytes(data)
        pool = _THEME_POOLS[theme]
        # 用字节哈希对字段做轻微扰动，使同类主题也有个体差异
        jitter = hashlib.md5(data).digest()[0] % 5
        profile = PhotoSemanticProfile(
            scene=list(pool["scene"]),
            subjects=list(pool["subjects"]),
            colors=list(pool["colors"]),
            lighting=list(pool["lighting"]),
            mood=list(pool["mood"]),
            style=list(pool["style"]),
            activities=list(pool["activities"]),
            location=list(pool["location"]),
            season=pool["season"],
            time_of_day=pool["time_of_day"],
            visual_keywords=list(pool["visual_keywords"]),
        )
        # 扰动：附加一个随图片变化的视觉关键词，增强区分度
        extra = ["氛围感", "光影", "故事感", "质感", "松弛感"][jitter]
        if extra not in profile.visual_keywords:
            profile.visual_keywords.insert(0, extra)
        log_event("photo_analyzed_heuristic", theme=theme, hint=hint[:40])
        return profile


class LLMPhotoAnalyzer(PhotoAnalyzer):
    """LLM 视觉分析器（OpenAI 兼容）。失败自动降级启发式。"""

    name = "llm-vision"

    def __init__(self, fallback: Optional[PhotoAnalyzer] = None):
        self.fallback = fallback or HeuristicPhotoAnalyzer()
        self.model = settings.AI_BASE_URL and settings.AI_BASE_URL or "gpt-4o-mini"
        # 用户可自定义视觉模型
        import os
        self.model = os.getenv("VIBE_VISION_MODEL", self.model)

    async def analyze(
        self, data: bytes, mime: str = "image/jpeg", hint: str = ""
    ) -> PhotoSemanticProfile:
        try:
            import httpx

            base_url = settings.AI_BASE_URL.rstrip("/") if settings.AI_BASE_URL \
                else "https://api.openai.com/v1"
            data_uri = f"data:{mime};base64,{base64.b64encode(data).decode()}"
            payload = {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": VISION_SYSTEM_PROMPT},
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": vision_user_prompt(hint)},
                            {"type": "image_url",
                             "image_url": {"url": data_uri}},
                        ],
                    },
                ],
                "temperature": 0.3,
                "max_tokens": 600,
            }
            headers = {"Authorization": f"Bearer {settings.AI_API_KEY}"}
            async with httpx.AsyncClient(timeout=30) as client:
                resp = await client.post(
                    f"{base_url}/chat/completions", json=payload, headers=headers
                )
                resp.raise_for_status()
                content = resp.json()["choices"][0]["message"]["content"]
            return _parse_vision_json(content)
        except Exception as exc:  # noqa: BLE001 - 任何失败都降级
            log_event("photo_llm_failed_fallback", error=str(exc)[:150])
            return await self.fallback.analyze(data, mime, hint)


def _parse_vision_json(content: str) -> PhotoSemanticProfile:
    """从 LLM 文本中解析 JSON → PhotoSemanticProfile。"""
    text = content.strip()
    # 去除可能出现的 ```json ``` 包裹
    m = re.search(r"\{.*\}", text, re.DOTALL)
    if not m:
        raise ValueError("no json found in vision response")
    obj = json.loads(m.group(0))
    return PhotoSemanticProfile(
        scene=obj.get("scene") or [],
        subjects=obj.get("subjects") or [],
        colors=obj.get("colors") or [],
        lighting=obj.get("lighting") or [],
        mood=obj.get("mood") or [],
        style=obj.get("style") or [],
        activities=obj.get("activities") or [],
        location=obj.get("location") or [],
        season=obj.get("season") or None,
        time_of_day=obj.get("time_of_day") or None,
        visual_keywords=obj.get("visual_keywords") or [],
    )


_ANALYZER: Optional[PhotoAnalyzer] = None


def get_analyzer() -> PhotoAnalyzer:
    """按配置选择分析器（单例）。"""
    global _ANALYZER
    if _ANALYZER is None:
        if settings.vision_ready:
            _ANALYZER = LLMPhotoAnalyzer()
            log_event("photo_analyzer", mode="llm")
        else:
            _ANALYZER = HeuristicPhotoAnalyzer()
            log_event("photo_analyzer", mode="heuristic")
    return _ANALYZER
