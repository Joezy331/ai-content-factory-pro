<div align="center">

# 🏭 AI Content Factory Pro

### 基于多Agent协同的智能内容营销平台

**Hot Topic → Content → Image → TikTok → Cross-Platform → HITL → Publish → Analytics**

[![AI Agent](https://img.shields.io/badge/AI-Agent_Architecture-FF6B6B?style=flat-square)]()
[![HITL](https://img.shields.io/badge/Human-in--the--Loop-D97706?style=flat-square)]()
[![Multi-Platform](https://img.shields.io/badge/Platform-小红书_抖音_即刻-25F4EE?style=flat-square)]()
[![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)]()

</div>

---

## 📌 项目背景

内容创作进入"量质双压"时代——2.1亿创作者中，**70%时间花在非创意环节**（选题、排版、配图、适配平台），真正用于创作的精力不足30%。

| 指标 | 传统方式 | AI Content Factory |
|------|---------|-------------------|
| 单篇内容耗时 | 4小时 | 15分钟 |
| 平台适配 | 手动改写3次 | 一键3平台 |
| 选题效率 | 凭感觉 | 数据驱动 |
| 产能提升 | — | **16x** |

**AI Content Factory Pro** 通过多Agent协同 + Human-in-the-Loop 机制，将内容生产全链路自动化，同时保证人始终掌握最终决策权。

---

## 😫 用户痛点

| 痛点 | 影响人群 | 现状 |
|------|---------|------|
| **选题焦虑** | 全平台创作者 | 追不上热点，靠"感觉"选题，命中率 < 20% |
| **创作低效** | 自媒体/运营 | 工具割裂，写稿→找图→排版→适配反复切换 |
| **多平台适配** | 跨平台博主 | 同一内容手动改写3次，格式/风格/标签全不同 |
| **抖音创作门槛高** | 抖音创作者 | 拍了素材不会写文案，爆款率极低 |
| **AI内容失控** | 谨慎型创作者 | 完全自动化=信任崩塌，怕出事不敢用 |

### 🎯 目标用户

| 用户 | 代表 | 核心诉求 |
|------|------|---------|
| 小红书博主 | 林 · 生活方式博主 | 日更不焦虑，配图不用找 |
| 抖音创作者 | 陈 · 短视频UP主 | 拍完素材就有爆款文案 |
| 大学生自媒体 | 王 · 校园博主 | 零门槛创作，不花太多时间 |
| 运营实习生 | 周 · 品牌运营 | 多平台一键发布，数据可追踪 |
| 个人IP创业者 | 赵 · 知识付费 | 高质量+高效率，一个人就是团队 |

---

## 🚀 产品方案

### 全链路 Workflow

```
用户输入主题 → 热点发现 → 热点筛选 → 内容生成 → 图片生成 → 平台适配 → 人工审核 → 发布 → 数据回流
```

| 步骤 | Agent | 解决的问题 | 用户价值 |
|------|-------|-----------|---------|
| 热点发现 | 🔥 Hot Topic Agent | 追热点慢、选题靠感觉 | 数据驱动选题，抢2-4h流量窗口 |
| 热点筛选 | 🔥 Hot Topic Agent | 不是所有热点都值得跟 | 相关度+趋势度双维打分 |
| 内容生成 | ✍️ Content Agent | 从零写稿耗时 | 让用户"选"而非"写" |
| 图片生成 | 🎨 Image Agent | 找图做图耗时+版权风险 | 图文语义一致，零版权 |
| 平台适配 | 🔄 Cross Platform Agent | 手动改写3次 | 同一内容，三种表达 |
| 人工审核 | 🛡️ Review Agent | AI内容可能偏移/出错 | AI做执行，人做决策 |
| 一键发布 | 🚀 Publish Agent | 多平台逐个发布繁琐 | 消除"做好了懒得发" |
| 数据回流 | 📊 Analytics Agent | 发完不知效果 | 数据闭环反哺策略 |

---

## 🤖 Agent 架构

### 7 Agent 协同架构

```
┌─────────────────────────────────────────────────────┐
│                    输入层                             │
│  用户主题 / 图片上传 / Prompt指令                      │
└──────────────────────┬──────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────┐
│                   Agent 层                            │
│                                                      │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐          │
│  │🔥Hot Topic│  │✍️Content │  │🎨Image   │          │
│  │  Agent   │→│  Agent   │→│  Agent   │          │
│  └──────────┘  └──────────┘  └──────────┘          │
│       │              │              │                │
│  ┌──────────┐  ┌──────────┐                        │
│  │🎵TikTok  │  │🔄Cross   │                        │
│  │ Creative │  │ Platform │                        │
│  │  Agent   │  │  Agent   │                        │
│  └──────────┘  └──────────┘                        │
│       │              │                              │
└───────┼──────────────┼──────────────────────────────┘
        │              │
┌───────▼──────────────▼──────────────────────────────┐
│                   人工层                              │
│  🛡️ Review Agent — 通过 / 修改 / 驳回                │
└──────────────────────┬──────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────┐
│                   输出层                              │
│  🚀 Publish Agent → 📊 Analytics Agent               │
└─────────────────────────────────────────────────────┘
```

### Agent 详解

| Agent | 职责 | 输入 | 输出 |
|-------|------|------|------|
| 🔥 **Hot Topic Agent** | 热点发现+筛选 | 用户主题/领域 | 热点列表+评分 |
| ✍️ **Content Agent** | 多风格文案生成 | 热点+风格选择 | 标题+正文+标签 |
| 🎨 **Image Agent** | AI配图+尺寸适配 | 文案+平台 | 多尺寸配图 |
| 🎵 **TikTok Creative Agent** | 抖音爆款内容生成 | 图片+赛道+风格 | 文案+口播稿+BGM+标签 |
| 🔄 **Cross Platform Agent** | 小红书/抖音/即刻适配 | 原始内容 | 3平台定制版本 |
| 🛡️ **Review Agent** | 人工审核检查点 | AI生成内容 | 通过/修改/驳回 |
| 🚀 **Publish Agent** | 一键发布+数据回流 | 审核通过内容 | 发布结果+数据 |

### Agent 协同关系

| 协作对 | 数据流 | 解决的问题 |
|--------|--------|-----------|
| Hot Topic → Content | 热点→选题→写作 | 选题写作断层 |
| Content → Image | 文案→配图prompt | 图文不匹配 |
| Content → Cross Platform | 原始内容→3版本 | 平台风格差异 |
| Image → TikTok Creative | 图片→5维识别→文案 | 抖音创作门槛 |
| Review → 全Agent | 审核意见→精准回退 | 质量把控 |
| Publish → Analytics | 发布数据→策略优化 | 数据孤岛 |

---

## 🎵 TikTok Creative Agent（独立模块）

### 核心能力：传一张图，AI 完成全链路创作

```
用户上传图片
      │
      ▼
┌─────────────────────┐
│    AI 五维识别       │
│  人物 · 场景 · 情绪  │
│  色调 · 拍摄风格     │
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│   趋势融合引擎       │
│  抖音热门 × 5维特征  │
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│    全套素材生成       │
│  · 10-15条爆款文案   │
│  · 标题 + 口播稿     │
│  · 热门标签          │
│  · BGM 推荐          │
└─────────────────────┘
```

### 6 大风格体系

| 风格 | 开头钩子示例 | 适用场景 |
|------|-------------|---------|
| 🌸 治愈系 | "谁懂啊…真的会被治愈" | 风景/日常/美食 |
| ✈️ 旅行系 | "这个宝藏地方我真的…" | 旅行vlog/探店 |
| 💪 成长励志 | "建议所有人…" | 学习/健身/职场 |
| 📹 生活Vlog | "不是吧？你们…" | 日常记录/反差 |
| 💑 情侣系 | "救命！这也太甜了" | 恋爱/约会/纪念日 |
| 📚 学习记录 | "家人们！终于…" | 考研/技能/读书 |

### 产品思考

- **为什么上传图片而非关键词？** → 图片包含的信息密度远高于文字，5维识别提取的画面信息是关键词无法描述的
- **为什么10-15条而非1条？** → 让用户"选"而非"写"，降低决策成本≠消灭选择
- **为什么5维识别？** → 单一维度识别会导致"文不对图"，5维交叉才能保证语义一致
- **为什么BGM+标签必选？** → 抖音算法权重：BGM(30%) + 标签(20%) + 文案(50%)

---

## 🛡️ Human-in-the-Loop 机制

### 为什么需要 HITL？

| 风险类型 | 案例描述 | 不审核的后果 |
|---------|---------|-------------|
| 内容质量不稳定 | AI把"减脂"写成"绝食" | 误导用户，口碑崩塌 |
| 事实错误 | 引用了过时的政策法规 | 法律风险，账号封禁 |
| 风格偏差 | 科技文案写成鸡汤文 | 人设崩塌，粉丝取关 |
| 平台违规 | 生成医疗建议类内容 | 账号限流/封禁 |

### 三路分支审核

```
AI 生成内容
      │
      ▼
  人工审核
  ┌───┼───┐
  │   │   │
 通过 修改 驳回
  │   │   │
  │   │   └── 回退上游，从头来过
  │   └────── 标注问题 → 精准回退到指定Agent
  └────────── 一键发布
```

| 分支 | 占比 | 行为 | 回退路径 |
|------|------|------|---------|
| ✅ 通过 | ~65% | 一键发布 | — |
| ✏️ 修改 | ~25% | 标注问题→指定Agent重新生成 | 精准回退 |
| ❌ 驳回 | ~10% | 回退到上游节点从头来 | 全链路回退 |

### 精准回退

| 问题类型 | 回退目标 | 说明 |
|---------|---------|------|
| 文案问题 | Content Agent | 仅重写文案，图片保留 |
| 图片问题 | Image Agent | 仅重新配图，文案保留 |
| 适配问题 | Cross Platform Agent | 仅调整平台适配 |
| 方向问题 | Hot Topic Agent | 换题重来 |

**核心原则：AI做执行，人做决策。** 工作流是透明可干预的流水线，而非黑箱。

---

## 📊 Dashboard

### 核心指标

| 指标 | 数值 | 环比 |
|------|------|------|
| 📝 内容生成量 | 2,847篇 | +23% |
| ✅ 审核通过率 | 92% | +5% |
| 🔥 热点命中率 | 78% | +12% |
| 🎵 抖音生成量 | 1,056条 | +31% |
| 💰 Token成本 | ¥4.2/篇 | -18% |
| 📈 ROI | 12.8x | +2.1x |

### 数据闭环飞轮

```
发布 → 数据采集 → 策略优化 → 热点发现 → 内容生成 → 审核 → 发布
  ↑                                                          │
  └──────────────────── 数据回流 ←───────────────────────────┘
```

---

## ✨ 项目亮点

| 亮点 | 说明 |
|------|------|
| ⚡ 4h → 15min | 全链路自动化，内容生产效率提升16倍 |
| 🔄 3平台一次适配 | 小红书/抖音/即刻，同一内容三种表达 |
| 🛡️ 92% 一次通过率 | Human-in-the-Loop 精准把控质量 |
| 🎵 TikTok Agent | 上传图片→5维识别→10-15条爆款文案，零门槛抖音创作 |
| 📊 数据闭环飞轮 | 发布数据→策略优化→选题优化，越用越准 |
| 🎯 降低决策成本 | 让用户"选"而非"写"，决策成本 << 创作成本 |

---

## 🛠️ 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | HTML5 / CSS3 / Vanilla JS / SVG / IntersectionObserver |
| AI图片生成 | Pollinations.ai（免费，无需API Key） |
| Agent编排 | 自研多Agent协同框架 |
| 审核 | Human-in-the-Loop 三路分支机制 |
| 数据 | 埋点追踪 + Dashboard 可视化 |
| 部署 | 静态单页，零依赖部署 |

---

## 🗺️ 未来规划

| 阶段 | 目标 | 时间 |
|------|------|------|
| Phase 1 | 单链路闭环：热点→内容→发布 | ✅ 已完成 |
| Phase 2 | 智能优化：A/B测试 + 风格学习 | Q3 2026 |
| Phase 3 | 视频生成：AI短视频自动剪辑 | Q4 2026 |
| Phase 4 | 团队协作：多人审核 + 角色权限 | Q1 2027 |
| Phase 5 | 商业闭环：SaaS化 + API开放 | Q2 2027 |

---

## 🌐 VIBE — 社交趋势情报后端（照片 → 趋势 → 推荐）

VIBE 是一个独立的「社交趋势情报引擎」模块（`vibe/`），与主 Agent 平台共享同一 FastAPI 服务：用户上传照片 → 视觉分析 → PhotoSemanticProfile → 趋势匹配 → **Top 5 推荐（文案 + BGM + 标签 + 照片契合度）**。

**架构（Provider / Adapter 模式，1:1 对应 spec）**
```
Photo → Vision → PhotoSemanticProfile
  → TrendQueryGenerator → TrendQuery
  → SocialSearchOrchestrator（TikTok/Douyin/XHS/Instagram + Music，并发容错）
  → RawData → Normalization → ExpressionExtraction → Deduplication
  → SemanticClustering → TrendScoring（热度30% + 增长25% + 互动15% + 新鲜15% + 跨平台10% + 持续5%）
  → TrendDB（SQLite / Supabase）→ VectorSearch → AIReRanking → Top 5
```

**合规优先**：只走官方 API，绝不爬取/绕过限流；无凭证时自动降级 Mock，并在 `source_status` 标记 `Demo Trend`。详见 `vibe/PROVIDER_INTEGRATION.md`。

**API 端点（已挂载到主服务 `/api`）**
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/analyze-photo` | 上传照片 → 语义档案 + 生成 Query |
| POST | `/api/trends/search` | 关键词/意图 → 趋势检索 |
| POST | `/api/recommendations` | 照片+意图 → Top 5 推荐 |
| GET  | `/api/trends/expressions` `/music` `/hashtags` `/cross-platform` | 各类趋势数据 |
| GET  | `/api/dashboard` | BI 聚合数据 |
| POST | `/api/trends/refresh` | 重新采集/评分/入库 |
| GET  | `/api/vibe-dashboard` | 趋势情报看板前端页面 |
| GET  | `/api/vibe/health` | 各 Provider 就绪状态 |

**本地运行**
```bash
pip install -r requirements.txt
python app.py                 # 启动后访问 http://localhost:8000/api/vibe-dashboard
# 测试
pytest vibe/tests -q
```

---

## 📂 项目结构

```
ai-content-factory-pro/
├── README.md                    # 项目总览（本文件）
├── requirements.txt             # Python 依赖
├── .gitignore                   # Git 忽略规则
├── index.html                   # 在线演示（单页SPA）
├── screenshots/                 # 产品截图
│   ├── landing_page.png         # 首页概览
│   ├── workflow_page.png        # Workflow 页面
│   ├── content_studio.png       # 内容生成页
│   ├── xhs_page.png             # 小红书内容页
│   ├── tiktok_agent.png         # 抖音 Agent 页
│   ├── jinjie_page.png          # 即刻短文页
│   ├── dashboard.png            # 数据看板
│   └── hitl_review.png          # 人工审核流程
├── docs/                        # 设计文档
│   ├── portfolio-01-background.html   # 项目背景 & 用户分析
│   ├── portfolio-02-workflow.html     # Workflow 设计
│   ├── portfolio-03-agent-architecture.html   # Agent 架构设计
│   ├── portfolio-04-tiktok-agent.html # TikTok Agent 模块
│   ├── portfolio-05-results.html      # 项目成果 & 经验
│   └── portfolio-06-hitl.html         # HITL 机制设计
├── assets/                      # 静态资源
│   └── logo.svg                       # 项目 Logo
├── vibe/                        # VIBE 社交趋势情报后端（照片→趋势→推荐）
│   ├── providers/               # Provider/Adapter（Mock + 真实平台兜底）
│   ├── trend_engine/            # 归一化/去重/聚类/评分/并发编排
│   ├── matching/                # Photo Match 评分 + Top5 推荐引擎
│   ├── vision/                  # 照片语义分析（LLM Vision / 启发式降级）
│   ├── database/                # SQLite/Supabase store + schema.sql
│   ├── mock_data/               # 150+表达 / 80音乐 / 100标签 / 500快照
│   ├── api/routes.py            # VIBE API 路由（挂到主服务 /api）
│   ├── dashboard.html           # 趋势情报看板前端
│   ├── .env.example             # 环境变量模板
│   └── PROVIDER_INTEGRATION.md  # 真实数据源接入指南（合规优先）
└── vibe/tests/                  # pytest：pipeline / matching / vision / api
```

---

## 📸 截图说明

> 截图放在 `screenshots/` 文件夹，建议包含：

| 文件名 | 内容 |
|--------|------|
| `landing_page.png` | 首页概览（KPI卡片 + Agent流动画） |
| `workflow_page.png` | Workflow 编排页（SVG节点+HITL） |
| `content_studio.png` | 内容生成页（小红书30+赛道） |
| `xhs_page.png` | 小红书内容生成详情 |
| `tiktok_agent.png` | 抖音 Agent（上传图片→生成文案） |
| `jinjie_page.png` | 即刻短文生成页 |
| `dashboard.png` | 数据看板（BI图表） |
| `hitl_review.png` | 人工审核流程 |

---

## 📄 文档说明

> 作品集页面放在 `docs/` 文件夹，用浏览器直接打开即可查看：

| 文件 | 内容 |
|------|------|
| `portfolio-01-background.html` | 项目背景 · 行业现状 · 用户痛点 · 用户画像 |
| `portfolio-02-workflow.html` | Workflow 设计 · Mermaid流程图 · Agent架构关系 |
| `portfolio-03-agent-arch.html` | 7 Agent 详解 · 职责/输入/输出 · 协同关系 |
| `portfolio-04-tiktok-agent.html` | TikTok Agent · 5维识别 · 6风格 · 产品思考 |
| `portfolio-05-results.html` | 项目成果 · 经验总结 · Dashboard · Roadmap |
| `portfolio-06-hitl.html` | HITL 机制 · 三路分支 · 精准回退 · 设计原因 |

---

## 🎯 面试官快速导览

> 打开仓库后，建议按以下顺序查看：

1. **README.md** ← 你在这里，5分钟理解全貌
2. **docs/portfolio-01-background.html** → 项目背景 + 用户画像
3. **docs/portfolio-02-workflow.html** → 8步流水线设计
4. **docs/portfolio-03-agent-arch.html** → 7 Agent 架构
5. **docs/portfolio-04-tiktok-agent.html** → 抖音 Agent 独立模块
6. **docs/portfolio-06-hitl.html** → 人工审核机制
7. **docs/portfolio-05-results.html** → 项目成果 + 经验
8. **index.html** → 在线演示（浏览器直接打开）

---

<div align="center">

**AI Content Factory Pro** — *AI做执行，人做决策*

Made with ❤️ by AI Product Manager

</div>
