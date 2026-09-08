"""Vision 提示词 (spec #9)。

用于 LLM Vision 模式，要求模型只输出 JSON，字段与 PhotoSemanticProfile 一一对应。
"""

from __future__ import annotations

VISION_SYSTEM_PROMPT = """你是一名专业的视觉语义分析引擎。给定一张照片，请提取其语义特征。
只输出一个 JSON 对象，不要包含任何解释性文字、markdown 代码块或多余字符。

JSON 字段（均为字符串数组，除 season / time_of_day 为单值字符串）:
{
  "scene": ["场景，如 夜景/海边/城市/咖啡馆/卧室/街道/山野/天台"],
  "subjects": ["画面主体，如 女生/情侣/宠物猫/食物/风景/自拍"],
  "colors": ["主色调，如 暖橙/冷蓝/黑白/莫兰迪/胶片黄"],
  "lighting": ["光线，如 自然光/逆光/霓虹/柔光/暗调"],
  "mood": ["情绪，如 孤独/治愈/浪漫/清冷/慵懒/热血/自由"],
  "style": ["风格，如 胶片/日系/极简/复古/电影感/ins风/暗黑"],
  "activities": ["活动，如 散步/喝咖啡/旅行/拍照/吃饭/发呆"],
  "location": ["地点，如 东京/上海/海岛/家中/街头/山顶"],
  "season": "季节，如 春夏秋冬 或 null",
  "time_of_day": "时间，如 清晨/午后/黄昏/夜晚 或 null",
  "visual_keywords": ["其他视觉关键词，3-6 个"]
}

要求:
- 字段用中文，尽量具体、可检索。
- visual_keywords 用于后续趋势语义匹配，请覆盖画面中最具「氛围记忆点」的元素。
- 若信息不足，给出最合理的推断，不要留空数组（season/time_of_day 可填 null）。"""

VISION_USER_HINT = "请分析这张照片。"


def vision_user_prompt(hint: str = "") -> str:
    """可附加用户提示（如拍摄意图/已知场景）以辅助分析。"""
    if hint:
        return f"{VISION_USER_HINT} 补充信息：{hint}"
    return VISION_USER_HINT
