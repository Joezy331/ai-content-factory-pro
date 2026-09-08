# VIBE — 真实数据源接入指南 (PHASE 9)

> 本文件说明如何把 VIBE 从 **Mock 模式** 切换到 **真实平台 API**。
> 核心原则：**只走官方 API / 开放平台，绝不爬取或绕过平台限制 (spec #38)**。
> 任何 Provider 失败都不影响整体请求（并发容错 + 本地库兜底，spec #34）。

---

## 0. 架构回顾

```
Photo → Vision → PhotoSemanticProfile
                 → TrendQueryGenerator → TrendQuery
                 → SocialSearchOrchestrator
                      ├─ TikTokProvider   (research API)
                      ├─ DouyinProvider   (开放平台)
                      ├─ XiaohongshuProvider (开放平台)
                      ├─ InstagramProvider (Graph API)
                      └─ SpotifyProvider  (Web API)
                 → RawData → Normalization → ExpressionExtraction
                 → Deduplication → SemanticClustering → TrendScoring
                 → TrendDB (SQLite / Supabase)
                 → VectorSearch → AIReRanking → Top 5 Recommendations
```

所有平台数据都实现 `SocialTrendProvider` / `MusicProvider` 抽象接口
（`vibe/providers/base.py`）。切换真实数据源 = 实现对应 Provider，并在
`vibe/providers/__init__.py` 的 registry 中替换实现。**Trend Engine 代码零改动。**

---

## 1. 配置方式

所有密钥仅通过环境变量 / `.env.local` 注入（`vibe/config.py`），**绝不硬编码**。

```bash
# 全局
export MOCK_MODE=false                 # 关闭 Mock，启用真实 Provider（任一就绪即走真实）

# AI / Vision（照片理解）
export AI_API_KEY=sk-xxx
export AI_BASE_URL=https://api.openai.com/v1     # 或兼容端点
export VIBE_VISION_MODEL=gpt-4o-mini

# TikTok（海外，Research API）
export TIKTOK_CLIENT_KEY=xxx
export TIKTOK_CLIENT_SECRET=xxx
export TIKTOK_ACCESS_TOKEN=xxx
export TIKTOK_RESEARCH_API_BASE_URL=https://open.tiktokapis.com/v2/research

# 抖音（中国大陆，独立于 TikTok）
export DOUYIN_API_KEY=xxx
export DOUYIN_API_BASE_URL=https://open.douyin.com

# 小红书
export XHS_API_KEY=xxx
export XHS_API_BASE_URL=https://open.xiaohongshu.com

# Instagram（Meta Graph API）
export INSTAGRAM_ACCESS_TOKEN=xxx
export INSTAGRAM_APP_ID=xxx
export INSTAGRAM_APP_SECRET=xxx

# Music
export SPOTIFY_CLIENT_ID=xxx
export SPOTIFY_CLIENT_SECRET=xxx
export APPLE_MUSIC_TOKEN=xxx
```

`settings.*_ready` 属性会自动探测哪些 Provider 可用；未配置的自动降级到 Mock，
并在响应的 `source_status` 中标记为 `Demo Trend`。

---

## 2. 各平台接入要点

### 2.1 TikTok — Research API (海外)
- **官方文档**：`https://developers.tiktok.com/doc/research-api-reference`
- **合规**：仅 Research API（需申请 + OAuth2），用于公开趋势/话题研究；**禁止** 抓取网页或未授权端点。
- **接入点**：在 `TikTokProvider.search_posts / search_expressions / search_music / search_hashtags`
  中调用 Research API（如 `video/query`、`hashtag/query`），将返回映射为
  `RawSocialPost / RawExpression / RawMusic / RawHashtag`。
- **鉴权**：`TIKTOK_ACCESS_TOKEN`（Bearer）或 `client_key + client_secret` 走 OAuth。

### 2.2 抖音 — 开放平台 (中国大陆)
- **官方文档**：`https://open.douyin.com/`
- **合规**：使用抖音开放平台「话题/热榜」「音乐」等官方能力；**禁止** 爬虫。
- **接入点**：`DouyinProvider` 调用开放平台接口（如 `/hot/search/`、`/item/search/`），
  区域独立，与 TikTok 实现分离（spec #6）。

### 2.3 小红书 — 开放平台
- **官方文档**：`https://open.xiaohongshu.com/`
- **合规**：官方话题/笔记搜索接口；**禁止** 爬虫。
- **接入点**：`XiaohongshuProvider`。

### 2.4 Instagram — Graph API (Meta)
- **官方文档**：`https://developers.facebook.com/docs/instagram-api`
- **合规**：仅 Graph API（Business/Creator 账户授权）；**禁止** 抓取。
- **接入点**：`InstagramProvider`，用 `INSTAGRAM_ACCESS_TOKEN` 调 `/media`、`/hashtag`。

### 2.5 Spotify — Web API（音乐）
- **官方文档**：`https://developer.spotify.com/documentation/web-api`
- **接入点**：`SpotifyProvider`，Client Credentials 拿 token，调 `/search?type=track` 与
  `/audio-features` 获取 mood / genre，写入 `music` 表。
- **Apple Music**：`AppleMusicProvider` 用 `APPLE_MUSIC_TOKEN`（MusicKit/JWT）调 Search API。

---

## 3. Provider 实现模板

```python
# vibe/providers/tiktok_real.py
from .base import SocialTrendProvider, ProviderError
from ..config import settings
import httpx

class TikTokResearchProvider(SocialTrendProvider):
    name = "tiktok-research"

    @property
    def is_mock(self) -> bool:
        return not settings.tiktok_ready

    async def search_posts(self, query):
        if not settings.tiktok_ready:
            return []  # 交由 Mock 兜底（registry 内部分流）
        headers = {"Authorization": f"Bearer {settings.TIKTOK_ACCESS_TOKEN}"}
        async with httpx.AsyncClient() as c:
            r = await c.post(
                f"{settings.TIKTOK_RESEARCH_API_BASE_URL}/video/query",
                headers=headers, json={"query": {"hashtag": q} for q in query.keywords},
            )
            r.raise_for_status()
            return [_to_raw_post(item) for item in r.json()["data"]["videos"]]

    # ... 其余三个方法同理
```

在 `vibe/providers/__init__.py` 中：

```python
def get_social_providers():
    return {
        "tiktok": TikTokResearchProvider() if settings.tiktok_ready else TikTokProvider(),
        "douyin": DouyinProvider(),
        # ... 真实就绪即替换
    }
```

---

## 4. 数据库迁移（SQLite → Supabase/PostgreSQL）

- 开发/演示：`vibe/database/store.py`（SQLite，零依赖）。
- 生产：执行 `vibe/database/schema.sql` 到 Supabase，SQL 字段与 store 一一对应。
- 向量检索：当前用本地哈希嵌入（`trend_engine/embeddings.py`）。
  生产可替换为 `pgvector` 或 Embedding API——只需实现 `EmbeddingProvider` 接口，
  Trend Engine 不受影响（spec #24）。

---

## 5. 合规红线（务必遵守）

1. **只走官方 API**，所有密钥来自环境变量，不入库、不日志。
2. **不爬取、不绕过限流、不逆向私有接口**。
3. 无凭证时自动 Mock 兜底，并在 `source_status` 明确标记 `Demo Trend`。
4. 用户照片仅在内存中做语义分析，**不落盘、不上传第三方**（除非用户在 Vision 配置中明确授权）。
5. 速率限制：`RATE_LIMIT_PER_MINUTE`（默认 30）在 Orchestrator 层做并发控制。
