"""
AI Content Factory Pro — 基于多Agent协同的智能内容营销平台
=======================================================

多Agent架构: Hot Topic → Content → Image → TikTok → Cross Platform → Review → Publish
支持平台: 小红书 / 抖音 / 即刻
Human-in-the-Loop: 通过 / 修改 / 驳回 三路分支审核

启动方式:
    python app.py

依赖安装:
    pip install -r requirements.txt
"""

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from typing import Optional
import uvicorn
import json
import random
import os

# ==================== VIBE — Social Trend Intelligence Backend ====================
# 照片理解 → 趋势匹配 → Top 5 推荐。作为独立 router 挂载，不改动既有 7 个 Agent 路由。
try:
    from vibe.api.routes import router as vibe_router
    VIBE_AVAILABLE = True
except Exception as _vibe_err:  # pragma: no cover - 模块缺失不阻断主服务
    vibe_router = None
    VIBE_AVAILABLE = False
    print(f"[warn] VIBE 模块未加载: {_vibe_err}")

# ==================== App 初始化 ====================

app = FastAPI(
    title="AI Content Factory Pro",
    description="基于多Agent协同的智能内容营销平台",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 静态文件服务
app.mount("/static", StaticFiles(directory="assets"), name="assets")

# VIBE 路由挂载（照片理解 / 趋势匹配 / 推荐）
if VIBE_AVAILABLE:
    app.include_router(vibe_router)


# ==================== 数据模型 ====================

class TopicRequest(BaseModel):
    """热点发现请求"""
    keyword: str
    platform: str = "xhs"  # xhs / douyin / jinjie
    count: int = 10


class ContentRequest(BaseModel):
    """内容生成请求"""
    topic: str
    platform: str = "xhs"
    style: str = "default"
    niche: str = "科技AI"
    count: int = 5


class TikTokRequest(BaseModel):
    """抖音创意生成请求"""
    image_description: str = ""
    niche: str = "生活记录"
    style: str = "治愈温柔"
    count: int = 12


class ReviewRequest(BaseModel):
    """人工审核请求"""
    content_id: str
    action: str  # approve / modify / reject
    feedback: Optional[str] = None
    target_agent: Optional[str] = None


# ==================== Agent 定义 ====================

class HotTopicAgent:
    """热点发现 Agent — 数据驱动选题"""

    async def discover(self, keyword: str, platform: str, count: int = 10) -> list:
        """发现热点话题"""
        # 模拟热点数据 (实际接入微博/抖音/小红书热搜API)
        hot_topics = [
            {"title": f"{keyword}最新趋势解读", "heat": random.randint(70, 99), "trend": "up"},
            {"title": f"{keyword}入门必看指南", "heat": random.randint(60, 95), "trend": "up"},
            {"title": f"2026年{keyword}行业预测", "heat": random.randint(50, 90), "trend": "stable"},
            {"title": f"{keyword}踩坑经验分享", "heat": random.randint(55, 88), "trend": "up"},
            {"title": f"为什么大家都在讨论{keyword}", "heat": random.randint(65, 92), "trend": "up"},
            {"title": f"{keyword}改变了我的生活", "heat": random.randint(40, 85), "trend": "stable"},
            {"title": f"关于{keyword}的5个冷知识", "heat": random.randint(45, 80), "trend": "down"},
            {"title": f"用{keyword}实现副业月入过万", "heat": random.randint(60, 95), "trend": "up"},
            {"title": f"{keyword}避雷清单", "heat": random.randint(50, 88), "trend": "up"},
            {"title": f"新手如何快速上手{keyword}", "heat": random.randint(55, 90), "trend": "stable"},
        ]
        # 按热度排序，取top N
        hot_topics.sort(key=lambda x: x["heat"], reverse=True)
        return hot_topics[:count]


class ContentAgent:
    """内容生成 Agent — 多风格文案"""

    # 小红书30+赛道模板
    XHS_NICHES = [
        "科技AI", "农业", "生活", "美食探店", "旅行攻略", "穿搭OOTD",
        "美妆护肤", "健身减脂", "家居装修", "育儿早教", "情感心理",
        "读书笔记", "摄影", "宠物", "手工DIY", "汽车", "金融理财",
        "中医养生", "电影推荐", "音乐", "游戏电竞", "数码测评",
        "学习方法", "婚礼备婚", "减肥瘦身", "烘焙甜品", "绿植园艺",
        "副业赚钱", "考研", "职场", "创业", "护肤成分", "人际关系",
        "法律常识", "独立开发者", "英语学习",
    ]

    # 抖音14赛道
    DOUYIN_NICHES = [
        "生活记录", "美食探店", "旅行vlog", "穿搭分享", "知识分享",
        "情感治愈", "颜值变美", "搞笑段子", "热点评论", "技能教学",
        "萌宠日常", "健身运动", "好物推荐", "反差日常",
    ]

    # 即刻8分类
    JINJIE_CATEGORIES = [
        "科技互联网", "职场观察", "读书随想", "生活思考",
        "独立开发", "设计观察", "城市漫步", "极客日常",
    ]

    async def generate(self, topic: str, platform: str, style: str, niche: str, count: int) -> list:
        """生成内容"""
        results = []
        for i in range(count):
            if platform == "xhs":
                content = self._generate_xhs(topic, niche, style)
            elif platform == "douyin":
                content = self._generate_douyin(topic, niche, style)
            elif platform == "jinjie":
                content = self._generate_jinjie(topic, niche, style)
            else:
                content = self._generate_xhs(topic, niche, style)
            results.append(content)
        return results

    def _generate_xhs(self, topic: str, niche: str, style: str) -> dict:
        """小红书风格内容"""
        hooks = ["谁懂啊！", "我宣布！", "救命！这也太", "建议所有", "万万没想到！"]
        hook = random.choice(hooks)
        return {
            "title": f"{hook}{topic}｜{niche}必看",
            "body": f"今天来分享关于{topic}的心得✨\n\n{hook}真的绝了！\n\n1️⃣ 第一点：{topic}的核心在于坚持和方法\n2️⃣ 第二点：找到适合自己的节奏最重要\n3️⃣ 第三点：不要害怕犯错，每次都是成长\n\n💡 小tips：多看多练多总结，{topic}真的没有想象中那么难！\n\n#{niche} #{topic} #干货分享 #生活笔记",
            "tags": [f"#{niche}", f"#{topic}", "#干货分享", "#生活笔记"],
            "platform": "xhs",
        }

    def _generate_douyin(self, topic: str, niche: str, style: str) -> dict:
        """抖音风格内容"""
        style_hooks = {
            "治愈温柔": ["谁懂啊…", "太治愈了…", "被温暖到了…"],
            "热血励志": ["我宣布！", "建议所有人！", "直接封神！"],
            "搞笑幽默": ["笑死，", "不是吧？", "救命啊哈哈哈"],
            "文艺清新": ["风吹过的时候…", "时间会告诉你…", "慢慢来…"],
            "悬念钩子": ["万万没想到！", "你们绝对猜不到", "等等！先别划走"],
            "反差反转": ["以为…结果…", "本来想…没想到…", "说好的…呢？"],
            "人间清醒": ["说白了就是", "真相是", "别再被骗了"],
            "emo上头": ["直接破防…", "真的会谢…", "上头了…"],
            "直击痛点": ["是不是只有我", "别装了你也是", "扎心了"],
            "挑衅共鸣": ["这谁顶得住！", "狠狠拿捏！", "DNA动了！"],
        }
        hooks = style_hooks.get(style, ["家人们！"])
        hook = random.choice(hooks)
        return {
            "copy": f"{hook}{topic}这件事，{niche}人必须知道！",
            "title": f"{hook}{topic}",
            "voiceover": f"{hook}今天来聊聊{topic}，{niche}的朋友一定要看完！",
            "tags": [f"#{niche}", f"#{topic}", "#抖音热门", "#推荐"],
            "bgm": "治愈轻音乐",
            "platform": "douyin",
        }

    def _generate_jinjie(self, topic: str, niche: str, style: str) -> dict:
        """即刻风格内容"""
        style_hooks = {
            "观点输出": ["💡 ", "🔥 ", "说实话，"],
            "冷静分析": ["📊 ", "分析一下：", "数据说话："],
            "幽默吐槽": ["😂 ", "笑死，", "吐槽一下："],
            "深度思考": ["🧠 ", "思考一个问题：", "背后逻辑是："],
            "反直觉": ["🔄 ", "反常识的是：", "真相恰恰相反："],
        }
        hooks = style_hooks.get(style, ["💡 "])
        hook = random.choice(hooks)
        return {
            "body": f"{hook}关于{topic}，有一点想说：大部分人都在用1.0的方法应对2.0的世界。{niche}领域尤其明显。你焦虑的不是能力不足，是选择太多。真正的高手都在做减法。\n\n#{niche} #{topic} #深度思考",
            "tags": [f"#{niche}", f"#{topic}", "#深度思考"],
            "platform": "jinjie",
        }


class ImageAgent:
    """图片生成 Agent — AI配图"""

    async def generate(self, prompt: str, platform: str = "xhs") -> dict:
        """生成AI图片 (Pollinations.ai)"""
        dimensions = {
            "xhs": {"width": 1080, "height": 1440},    # 3:4
            "douyin": {"width": 1080, "height": 1920},  # 9:16
            "jinjie": {"width": 1200, "height": 630},   # 16:9
        }
        dim = dimensions.get(platform, dimensions["xhs"])
        seed = random.randint(1, 999999)
        encoded_prompt = prompt.replace(" ", "%20")
        url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width={dim['width']}&height={dim['height']}&seed={seed}&nologo=true"
        return {
            "url": url,
            "width": dim["width"],
            "height": dim["height"],
            "platform": platform,
        }


class TikTokCreativeAgent:
    """抖音创意 Agent — 图片理解 + 爆款文案"""

    async def analyze_image(self, image_description: str) -> dict:
        """5维图片识别"""
        return {
            "person": "年轻女性，休闲穿搭",
            "scene": "城市街拍，午后阳光",
            "emotion": "轻松愉悦，生活感",
            "color_tone": "暖色调，低饱和",
            "shooting_style": "手机随拍，自然光",
        }

    async def generate_copies(self, analysis: dict, niche: str, style: str, count: int) -> list:
        """生成抖音爆款文案"""
        agent = ContentAgent()
        results = []
        for i in range(count):
            content = agent._generate_douyin(
                topic=analysis.get("scene", "生活"),
                niche=niche,
                style=style,
            )
            content["image_analysis"] = analysis
            results.append(content)
        return results


class CrossPlatformAgent:
    """跨平台适配 Agent"""

    async def adapt(self, content: dict, target_platform: str) -> dict:
        """适配内容到目标平台"""
        source = content.get("platform", "xhs")
        if target_platform == source:
            return content

        # 模拟平台适配转换
        adapted = content.copy()
        adapted["platform"] = target_platform
        adapted["adapted_from"] = source
        return adapted


class ReviewAgent:
    """人工审核 Agent — HITL 三路分支"""

    async def review(self, content_id: str, action: str, feedback: str = None, target_agent: str = None) -> dict:
        """处理审核决策"""
        if action == "approve":
            return {
                "status": "approved",
                "content_id": content_id,
                "next_step": "publish",
            }
        elif action == "modify":
            return {
                "status": "modify",
                "content_id": content_id,
                "feedback": feedback,
                "target_agent": target_agent,
                "next_step": "regenerate",
            }
        elif action == "reject":
            return {
                "status": "rejected",
                "content_id": content_id,
                "feedback": feedback,
                "next_step": "restart",
            }
        else:
            raise HTTPException(status_code=400, detail=f"Invalid action: {action}")


class PublishAgent:
    """发布 Agent — 一键多平台发布"""

    async def publish(self, content: dict, platforms: list) -> dict:
        """发布到多平台"""
        results = {}
        for platform in platforms:
            results[platform] = {
                "status": "published",
                "post_id": f"{platform}_{random.randint(10000, 99999)}",
                "url": f"https://example.com/{platform}/post/{random.randint(10000, 99999)}",
            }
        return results


class AnalyticsAgent:
    """数据分析 Agent — Dashboard"""

    async def get_metrics(self) -> dict:
        """获取核心指标"""
        return {
            "content_generated": 2847,
            "review_pass_rate": 0.92,
            "hot_topic_hit_rate": 0.78,
            "douyin_content_generated": 1056,
            "token_cost_per_post": 4.2,
            "roi": 12.8,
            "weekly_change": {
                "content_generated": "+23%",
                "review_pass_rate": "+5%",
                "hot_topic_hit_rate": "+12%",
            }
        }


# ==================== Agent 实例 ====================

hot_topic_agent = HotTopicAgent()
content_agent = ContentAgent()
image_agent = ImageAgent()
tiktok_agent = TikTokCreativeAgent()
cross_platform_agent = CrossPlatformAgent()
review_agent = ReviewAgent()
publish_agent = PublishAgent()
analytics_agent = AnalyticsAgent()


# ==================== API 路由 ====================

@app.get("/")
async def root():
    """返回 SPA 页面"""
    if os.path.exists("index.html"):
        return FileResponse("index.html")
    return {"message": "AI Content Factory Pro API", "version": "2.0.0", "docs": "/docs"}


# --- 热点发现 ---
@app.post("/api/hot-topics")
async def discover_hot_topics(req: TopicRequest):
    """🔥 Hot Topic Agent: 发现热点"""
    topics = await hot_topic_agent.discover(req.keyword, req.platform, req.count)
    return {"agent": "HotTopicAgent", "data": topics}


# --- 内容生成 ---
@app.post("/api/content/generate")
async def generate_content(req: ContentRequest):
    """✍️ Content Agent: 生成内容"""
    contents = await content_agent.generate(
        req.topic, req.platform, req.style, req.niche, req.count
    )
    return {"agent": "ContentAgent", "data": contents}


# --- 图片生成 ---
@app.post("/api/image/generate")
async def generate_image(prompt: str = Form(...), platform: str = Form("xhs")):
    """🎨 Image Agent: 生成AI图片"""
    result = await image_agent.generate(prompt, platform)
    return {"agent": "ImageAgent", "data": result}


# --- 抖音创意生成 ---
@app.post("/api/tiktok/analyze")
async def analyze_tiktok_image(image: UploadFile = File(...)):
    """🎵 TikTok Agent: 图片5维识别"""
    # 实际接入视觉模型
    description = "上传图片的AI分析结果"
    analysis = await tiktok_agent.analyze_image(description)
    return {"agent": "TikTokCreativeAgent", "data": analysis}


@app.post("/api/tiktok/generate")
async def generate_tiktok_copies(req: TikTokRequest):
    """🎵 TikTok Agent: 生成抖音文案"""
    analysis = await tiktok_agent.analyze_image(req.image_description)
    copies = await tiktok_agent.generate_copies(analysis, req.niche, req.style, req.count)
    return {"agent": "TikTokCreativeAgent", "data": copies}


# --- 跨平台适配 ---
@app.post("/api/content/adapt")
async def adapt_content(content: dict, target_platform: str = "douyin"):
    """🔄 Cross Platform Agent: 平台适配"""
    adapted = await cross_platform_agent.adapt(content, target_platform)
    return {"agent": "CrossPlatformAgent", "data": adapted}


# --- 人工审核 ---
@app.post("/api/review")
async def review_content(req: ReviewRequest):
    """🛡️ Review Agent: 人工审核"""
    result = await review_agent.review(req.content_id, req.action, req.feedback, req.target_agent)
    return {"agent": "ReviewAgent", "data": result}


# --- 发布 ---
@app.post("/api/publish")
async def publish_content(content: dict, platforms: list = ["xhs", "douyin", "jinjie"]):
    """🚀 Publish Agent: 一键发布"""
    result = await publish_agent.publish(content, platforms)
    return {"agent": "PublishAgent", "data": result}


# --- 数据分析 ---
@app.get("/api/analytics")
async def get_analytics():
    """📊 Analytics Agent: Dashboard 数据"""
    metrics = await analytics_agent.get_metrics()
    return {"agent": "AnalyticsAgent", "data": metrics}


# --- 平台配置 ---
@app.get("/api/platforms")
async def get_platforms():
    """获取支持的平台和赛道"""
    return {
        "xhs": {
            "name": "小红书",
            "niches": ContentAgent.XHS_NICHES,
        },
        "douyin": {
            "name": "抖音",
            "niches": ContentAgent.DOUYIN_NICHES,
            "styles": [
                "治愈温柔", "热血励志", "搞笑幽默", "文艺清新", "悬念钩子",
                "反差反转", "人间清醒", "emo上头", "直击痛点", "挑衅共鸣",
            ],
        },
        "jinjie": {
            "name": "即刻",
            "categories": ContentAgent.JINJIE_CATEGORIES,
            "styles": ["观点输出", "冷静分析", "幽默吐槽", "深度思考", "反直觉"],
        },
    }


# ==================== 启动 ====================

@app.on_event("startup")
async def _vibe_startup():
    """VIBE：DB 为空时自动种子（首次启动 / 测试）。"""
    if VIBE_AVAILABLE:
        try:
            from vibe.database.store import get_store
            from vibe.trend_engine.pipeline import ensure_seeded
            ensure_seeded(get_store())
        except Exception as _e:  # pragma: no cover
            print(f"[warn] VIBE 种子初始化失败: {_e}")


if __name__ == "__main__":
    print("🏭 AI Content Factory Pro 启动中...")
    print("📖 API文档: http://localhost:8000/docs")
    print("🌐 前端页面: http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)
