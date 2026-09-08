-- VIBE — Social Trend Intelligence Database Schema
-- 目标数据库: PostgreSQL / Supabase (生产) ；运行时 Demo 使用 SQLite (见 store.py)
-- 迁移到 Supabase 时: 启用 pgvector 扩展，embedding 列使用 vector(256)

-- CREATE EXTENSION IF NOT EXISTS vector;

-- ==================== trends ====================
CREATE TABLE IF NOT EXISTS trends (
    id                   TEXT PRIMARY KEY,          -- trend 唯一 ID
    platform             TEXT NOT NULL,             -- tiktok/douyin/xiaohongshu/instagram
    type                 TEXT NOT NULL,             -- EXPRESSION/CAPTION/LYRIC_FRAGMENT/MEME/COMMENT
    content              TEXT NOT NULL,             -- 原文
    normalized_content   TEXT NOT NULL,             -- 归一化后（去重键）
    heat_score           REAL DEFAULT 0,            -- 当前热度
    growth_rate          REAL DEFAULT 0,            -- 增长率 (%)
    engagement_score     REAL DEFAULT 0,            -- 互动分
    freshness_score      REAL DEFAULT 0,            -- 新鲜度
    cross_platform_score REAL DEFAULT 0,            -- 跨平台扩散分
    consistency_score    REAL DEFAULT 0,            -- 持续性
    trend_score          REAL DEFAULT 0,            -- 综合趋势分 (加权)
    trend_status         TEXT DEFAULT 'EMERGING',   -- EMERGING/RISING/HOT/PEAK/COOLING/EXPIRED
    source_status        TEXT DEFAULT 'Demo Trend', -- Verified Trend/Demo Trend/AI Adapted
    emotion              TEXT DEFAULT '[]',         -- JSON array
    style                TEXT DEFAULT '[]',
    scene                TEXT DEFAULT '[]',
    cluster_id           TEXT,
    source_url           TEXT,
    first_seen           TIMESTAMP,
    last_seen            TIMESTAMP,
    created_at           TIMESTAMP DEFAULT NOW(),
    updated_at           TIMESTAMP DEFAULT NOW(),
    embedding            TEXT                     -- JSON array of floats (本地哈希嵌入；Supabase 用 vector(256))
    -- Supabase/pgvector: 生产环境可将 embedding 改为 vector(256) 并建 ivfflat 索引
);

CREATE INDEX IF NOT EXISTS idx_trends_normalized ON trends(normalized_content);
CREATE INDEX IF NOT EXISTS idx_trends_status ON trends(trend_status);
CREATE INDEX IF NOT EXISTS idx_trends_platform ON trends(platform);
CREATE INDEX IF NOT EXISTS idx_trends_score ON trends(trend_score DESC);
-- Supabase: CREATE INDEX idx_trends_embedding ON trends USING ivfflat (embedding vector_cosine_ops);

-- ==================== music (Canonical Music Entity, spec #19) ====================
CREATE TABLE IF NOT EXISTS music (
    id               TEXT PRIMARY KEY,
    canonical_title  TEXT NOT NULL,   -- 规范化标题（去除 DJ Version/Remix 后缀）
    title            TEXT NOT NULL,   -- 原始标题
    artist           TEXT NOT NULL,
    album            TEXT,
    genre            TEXT,
    mood             TEXT DEFAULT '[]',
    source_url       TEXT,
    created_at       TIMESTAMP DEFAULT NOW(),
    updated_at       TIMESTAMP DEFAULT NOW()
);

-- ==================== music_platform_trends ====================
CREATE TABLE IF NOT EXISTS music_platform_trends (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,  -- PG: BIGSERIAL
    music_id       TEXT NOT NULL REFERENCES music(id),
    platform       TEXT NOT NULL,
    usage_count    INTEGER DEFAULT 0,
    heat_score     REAL DEFAULT 0,
    growth_rate    REAL DEFAULT 0,
    snapshot_time  TIMESTAMP DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_mpt_music ON music_platform_trends(music_id);

-- ==================== hashtags ====================
CREATE TABLE IF NOT EXISTS hashtags (
    id           TEXT PRIMARY KEY,   -- {tag}|{platform}
    platform     TEXT NOT NULL,
    tag          TEXT NOT NULL,
    heat_score   REAL DEFAULT 0,
    growth_rate  REAL DEFAULT 0,
    category     TEXT,
    created_at   TIMESTAMP DEFAULT NOW(),
    updated_at   TIMESTAMP DEFAULT NOW()
);

-- ==================== trend_snapshots (时间序列, 支撑 growth rate) ====================
CREATE TABLE IF NOT EXISTS trend_snapshots (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,  -- PG: BIGSERIAL
    trend_key    TEXT NOT NULL,     -- {trend_id}|{platform}
    platform     TEXT,
    type         TEXT,
    timestamp    TIMESTAMP NOT NULL,
    heat_score   REAL DEFAULT 0,
    usage_count  INTEGER DEFAULT 0,
    growth_rate  REAL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_snapshots_key ON trend_snapshots(trend_key, timestamp);
