"""VIBE API 路由实现。

端点一览 (spec #32):
- POST /api/analyze-photo          上传照片 → PhotoSemanticProfile + 生成 Query
- POST /api/trends/search          关键词/意图 → 匹配趋势（含并发编排）
- POST /api/recommendations        照片+意图 → Top 5 推荐（Expression+BGM+Hashtags）
- GET  /api/trends/expressions     热门表达
- GET  /api/trends/music           上升趋势音乐
- GET  /api/trends/hashtags        热门标签
- GET  /api/trends/cross-platform  跨平台趋势
- GET  /api/dashboard              BI 聚合数据
- POST /api/trends/refresh         重新采集/评分/入库
"""

from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, File, Form, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
import os

from ..config import settings
from ..database.store import get_store
from ..logging_util import log_event
from ..matching import get_recommendation_engine
from ..providers.types import PhotoSemanticProfile, Platform
from ..trend_engine.orchestrator import orchestrate_search
from ..trend_engine.pipeline import ensure_seeded, refresh_trends
from ..trend_engine.query_generator import generate_query, parse_intent
from ..vision import get_analyzer

router = APIRouter(prefix="/api", tags=["VIBE"])


# ==================== 请求模型 ====================

class TrendSearchRequest(BaseModel):
    keywords: list[str] = []
    platform: Optional[str] = None
    intent: str = ""


class RecommendationRequest(BaseModel):
    intent: str = ""
    platform: Optional[str] = None


# ==================== 依赖 ====================

def _store():
    store = get_store()
    ensure_seeded(store)
    return store


def _profile_to_dict(p: PhotoSemanticProfile) -> dict:
    return {
        "scene": p.scene, "subjects": p.subjects, "colors": p.colors,
        "lighting": p.lighting, "mood": p.mood, "style": p.style,
        "activities": p.activities, "location": p.location,
        "season": p.season, "time_of_day": p.time_of_day,
        "visual_keywords": p.visual_keywords,
        "semantic_text": p.semantic_text(),
    }


# ==================== 端点 ====================

@router.post("/analyze-photo")
async def analyze_photo(
    file: UploadFile = File(...),
    intent: str = Form(""),
    platform: Optional[str] = Form(None),
):
    """上传照片 → 语义档案 + TrendQuery (spec #9 / #10 / #11)。"""
    data = await file.read()
    mime = file.content_type or "image/jpeg"
    analyzer = get_analyzer()
    profile = await analyzer.analyze(data, mime, hint=intent)

    parsed_intent = parse_intent(intent)
    plat = Platform(platform) if platform else None
    query = generate_query(profile, parsed_intent, plat)

    log_event("api_analyze_photo", bytes=len(data), analyzer=analyzer.name)
    return {
        "photo_profile": _profile_to_dict(profile),
        "intent": {
            "raw": parsed_intent.raw,
            "popularity": parsed_intent.popularity,
            "recency": parsed_intent.recency,
            "tone": parsed_intent.tone,
            "exclusions": parsed_intent.exclusions,
        },
        "query": {
            "keywords": query.keywords,
            "emotions": query.emotions,
            "styles": query.styles,
            "scenes": query.scenes,
            "platform": query.platform.value if query.platform else None,
        },
        "vision_mode": analyzer.name,
    }


@router.post("/trends/search")
async def trends_search(req: TrendSearchRequest):
    """关键词/意图 → 趋势检索（并发编排 + 本地库兜底, spec #12 / #34）。"""
    store = _store()
    parsed_intent = parse_intent(req.intent)
    plat = Platform(req.platform) if req.platform else None

    # 构造最小 Profile（用关键词充当 scene/visual_keywords）以生成 Query
    from ..providers.types import PhotoSemanticProfile as PSP
    pseudo = PSP(
        scene=req.keywords[:3],
        visual_keywords=req.keywords,
        mood=parsed_intent.tone,
    )
    query = generate_query(pseudo, parsed_intent, plat)

    outcome = await orchestrate_search(query, platforms=[req.platform] if req.platform else None)

    # 本地库补充：按关键词匹配 content
    kw = " ".join(req.keywords)
    local = store.get_all_trends(platform=req.platform, limit=200) if req.platform \
        else store.get_all_trends(limit=200)
    if kw:
        local = [t for t in local if kw in t.content] or local[:20]
    else:
        local = local[:20]

    return {
        "query": {
            "keywords": query.keywords, "emotions": query.emotions,
            "styles": query.styles, "scenes": query.scenes,
        },
        "orchestration": outcome.summary(),
        "expressions": [
            {
                "text": t.content, "platform": t.platform.value,
                "trend_score": t.trend_score, "growth_rate": t.growth_rate,
                "status": t.trend_status.value,
                "source_status": t.source_status.value,
                "emotion": t.emotion, "style": t.style,
            }
            for t in local
        ],
    }


@router.post("/recommendations")
async def recommendations(
    file: Optional[UploadFile] = File(None),
    intent: str = Form(""),
    platform: Optional[str] = Form(None),
):
    """照片 + 意图 → Top 5 推荐 (spec #25 / #26 / #27)。"""
    store = _store()
    parsed_intent = parse_intent(intent)

    if file is not None and file.filename:
        data = await file.read()
        mime = file.content_type or "image/jpeg"
        profile = await get_analyzer().analyze(data, mime, hint=intent)
    else:
        # 无照片：用空档案，匹配主要依赖 trend_score 与意图
        profile = PhotoSemanticProfile()

    engine = get_recommendation_engine()
    engine.store = store
    opts = engine.recommend(profile, parsed_intent, platform=platform, top_n=5)

    log_event("api_recommendations", count=len(opts), has_photo=file is not None)
    return {
        "photo_profile": _profile_to_dict(profile),
        "intent": {
            "raw": parsed_intent.raw, "tone": parsed_intent.tone,
            "exclusions": parsed_intent.exclusions,
        },
        "recommendations": [o.__dict__ for o in opts],
    }


@router.get("/trends/expressions")
async def trends_expressions(platform: Optional[str] = None, limit: int = 30):
    store = _store()
    rows = store.get_all_trends(type_filter="EXPRESSION", platform=platform, limit=limit)
    return {
        "count": len(rows),
        "expressions": [
            {
                "text": r.content, "platform": r.platform.value,
                "trend_score": r.trend_score, "growth_rate": r.growth_rate,
                "status": r.trend_status.value,
                "source_status": r.source_status.value,
                "emotion": r.emotion, "style": r.style,
                "cluster_theme": r.cluster_id.split(":", 1)[1] if r.cluster_id and ":" in r.cluster_id else None,
            }
            for r in rows
        ],
    }


@router.get("/trends/music")
async def trends_music(limit: int = 30):
    store = _store()
    return {"count": limit, "music": store.get_music_trends(limit=limit)}


@router.get("/trends/hashtags")
async def trends_hashtags(limit: int = 30):
    store = _store()
    return {"count": limit, "hashtags": store.get_hashtag_trends(limit=limit)}


@router.get("/trends/cross-platform")
async def trends_cross_platform(limit: int = 20):
    store = _store()
    rows = store._conn.execute(
        """
        SELECT normalized_content, COUNT(DISTINCT platform) AS platforms,
               MAX(trend_score) AS max_score,
               GROUP_CONCAT(DISTINCT platform) AS plist
        FROM trends GROUP BY normalized_content
        HAVING COUNT(DISTINCT platform) > 1
        ORDER BY platforms DESC, max_score DESC LIMIT ?
        """,
        (limit,),
    ).fetchall()
    return {
        "count": len(rows),
        "cross_platform": [
            {
                "content": r["normalized_content"],
                "platforms": r["platforms"],
                "platform_list": (r["plist"] or "").split(","),
                "max_score": r["max_score"],
            }
            for r in rows
        ],
    }


@router.get("/dashboard")
async def dashboard():
    store = _store()
    return store.dashboard_data()


@router.post("/trends/refresh")
async def trends_refresh():
    """重新采集 → 评分 → 聚类 → 入库 → 快照 (spec #31)。"""
    store = _store()
    stats = refresh_trends(store)
    log_event("api_trends_refresh", **stats)
    return {"status": "ok", "stats": stats}


@router.get("/vibe/health")
async def vibe_health():
    return {
        "mock_mode": settings.MOCK_MODE,
        "vision_ready": settings.vision_ready,
        "providers": {
            "tiktok": settings.tiktok_ready,
            "douyin": settings.douyin_ready,
            "xhs": settings.xhs_ready,
            "instagram": settings.instagram_ready,
            "spotify": settings.spotify_ready,
        },
    }


@router.get("/vibe-dashboard")
async def vibe_dashboard_ui():
    """VIBE 趋势情报看板前端页面 (spec #30)。"""
    path = os.path.join(os.path.dirname(__file__), "..", "dashboard.html")
    return FileResponse(path)
