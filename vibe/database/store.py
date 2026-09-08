"""TrendStore — SQLite 运行时实现（零外部依赖，Demo/开发即开即用）。

生产环境迁移 Supabase/PostgreSQL：执行 database/schema.sql 即可，
本模块的 SQL 与 schema.sql 字段一一对应。
"""

from __future__ import annotations

import json
import os
import sqlite3
import threading
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

from ..providers.types import (
    Engagement, ExpressionType, Platform, SourceStatus, TrendRecord, TrendStatus,
)

_SCHEMA_PATH = Path(__file__).parent / "schema.sql"

# schema.sql 中 PG 专有语法 → SQLite 等价替换
_PG_TO_SQLITE = [
    ("BIGSERIAL", "INTEGER"),
    ("AUTOINCREMENT", "AUTOINCREMENT"),
    ("TIMESTAMP DEFAULT NOW()", "TIMESTAMP DEFAULT CURRENT_TIMESTAMP"),
    ("REFERENCES music(id)", ""),
]


class TrendStore:
    """线程安全的 SQLite 趋势数据库。"""

    def __init__(self, db_path: str = "vibe.db"):
        self.db_path = db_path
        self._lock = threading.Lock()
        self._conn = sqlite3.connect(db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._init_schema()

    # ---------- 初始化 ----------

    def _init_schema(self) -> None:
        sql = _SCHEMA_PATH.read_text(encoding="utf-8")
        for pg, lite in _PG_TO_SQLITE:
            sql = sql.replace(pg, lite)
        with self._lock, self._conn:
            self._conn.executescript(sql)

    def close(self) -> None:
        self._conn.close()
        if self.db_path != ":memory:" and os.path.exists(self.db_path):
            # Demo 库文件由调用方决定是否保留
            pass

    # ---------- Trends ----------

    def upsert_trends(self, records: list[TrendRecord]) -> int:
        now = datetime.utcnow().isoformat()
        with self._lock, self._conn:
            for r in records:
                self._conn.execute(
                    """
                    INSERT INTO trends (id, platform, type, content, normalized_content,
                        heat_score, growth_rate, engagement_score, freshness_score,
                        cross_platform_score, consistency_score, trend_score,
                        trend_status, source_status, emotion, style, scene,
                        cluster_id, source_url, first_seen, last_seen,
                        created_at, updated_at, embedding)
                    VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                    ON CONFLICT(id) DO UPDATE SET
                        heat_score=excluded.heat_score,
                        growth_rate=excluded.growth_rate,
                        engagement_score=excluded.engagement_score,
                        freshness_score=excluded.freshness_score,
                        cross_platform_score=excluded.cross_platform_score,
                        consistency_score=excluded.consistency_score,
                        trend_score=excluded.trend_score,
                        trend_status=excluded.trend_status,
                        emotion=excluded.emotion, style=excluded.style,
                        scene=excluded.scene, cluster_id=excluded.cluster_id,
                        last_seen=excluded.last_seen,
                        updated_at=excluded.updated_at,
                        embedding=excluded.embedding
                    """,
                    (
                        r.id, r.platform.value, r.type.value, r.content,
                        r.normalized_content, r.heat_score, r.growth_rate,
                        r.engagement_score, r.freshness_score,
                        r.cross_platform_score, r.consistency_score,
                        r.trend_score, r.trend_status.value,
                        r.source_status.value,
                        json.dumps(r.emotion, ensure_ascii=False),
                        json.dumps(r.style, ensure_ascii=False),
                        json.dumps(r.scene, ensure_ascii=False),
                        r.cluster_id, r.source_url,
                        (r.first_seen or datetime.utcnow()).isoformat(),
                        (r.last_seen or datetime.utcnow()).isoformat(),
                        now, now,
                        json.dumps(r.embedding or []),
                    ),
                )
        return len(records)

    def _row_to_record(self, row: sqlite3.Row) -> TrendRecord:
        return TrendRecord(
            id=row["id"],
            platform=Platform(row["platform"]),
            type=ExpressionType(row["type"]),
            content=row["content"],
            normalized_content=row["normalized_content"],
            heat_score=row["heat_score"] or 0,
            growth_rate=row["growth_rate"] or 0,
            engagement_score=row["engagement_score"] or 0,
            freshness_score=row["freshness_score"] or 0,
            cross_platform_score=row["cross_platform_score"] or 0,
            consistency_score=row["consistency_score"] or 0,
            trend_score=row["trend_score"] or 0,
            trend_status=TrendStatus(row["trend_status"]),
            source_status=SourceStatus(row["source_status"]),
            emotion=json.loads(row["emotion"] or "[]"),
            style=json.loads(row["style"] or "[]"),
            scene=json.loads(row["scene"] or "[]"),
            cluster_id=row["cluster_id"],
            source_url=row["source_url"],
            first_seen=_parse_ts(row["first_seen"]),
            last_seen=_parse_ts(row["last_seen"]),
            embedding=json.loads(row["embedding"] or "[]") or None,
        )

    def get_all_trends(
        self, type_filter: Optional[str] = None,
        platform: Optional[str] = None,
        min_score: float = 0,
        limit: int = 500,
    ) -> list[TrendRecord]:
        q = "SELECT * FROM trends WHERE trend_score >= ?"
        params: list[Any] = [min_score]
        if type_filter:
            q += " AND type = ?"
            params.append(type_filter)
        if platform:
            q += " AND platform = ?"
            params.append(platform)
        q += " ORDER BY trend_score DESC LIMIT ?"
        params.append(limit)
        with self._lock:
            rows = self._conn.execute(q, params).fetchall()
        return [self._row_to_record(r) for r in rows]

    # ---------- Music ----------

    def upsert_music(self, entries: list[dict]) -> None:
        from ..music.music_resolver import canonical_title

        now = datetime.utcnow().isoformat()
        with self._lock, self._conn:
            for m in entries:
                music_id = m["id"]
                self._conn.execute(
                    """
                    INSERT INTO music (id, canonical_title, title, artist, album,
                        genre, mood, created_at, updated_at)
                    VALUES (?,?,?,?,?,?,?,?,?)
                    ON CONFLICT(id) DO UPDATE SET
                        canonical_title=excluded.canonical_title,
                        title=excluded.title, artist=excluded.artist,
                        genre=excluded.genre, mood=excluded.mood,
                        updated_at=excluded.updated_at
                    """,
                    (
                        music_id, canonical_title(m["title"]), m["title"],
                        m["artist"], m.get("album"), m.get("genre"),
                        json.dumps(m.get("mood", []), ensure_ascii=False),
                        now, now,
                    ),
                )
                for platform in m.get("platforms", []):
                    self._conn.execute(
                        """
                        INSERT INTO music_platform_trends
                            (music_id, platform, usage_count, heat_score,
                             growth_rate, snapshot_time)
                        VALUES (?,?,?,?,?,?)
                        ON CONFLICT DO NOTHING
                        """,
                        (
                            music_id, platform,
                            m.get("usage_count", 0), m.get("base_heat", 0),
                            m.get("growth_rate", 0), now,
                        ),
                    )

    def get_music_trends(self, limit: int = 50) -> list[dict]:
        with self._lock:
            rows = self._conn.execute(
                """
                SELECT m.id, m.title, m.artist, m.genre, m.mood,
                       MAX(mpt.heat_score) AS heat,
                       MAX(mpt.growth_rate) AS growth,
                       COUNT(mpt.platform) AS platform_count
                FROM music m JOIN music_platform_trends mpt ON m.id = mpt.music_id
                GROUP BY m.id ORDER BY heat DESC LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [
            {
                "id": r["id"], "title": r["title"], "artist": r["artist"],
                "genre": r["genre"], "mood": json.loads(r["mood"] or "[]"),
                "heat_score": r["heat"] or 0, "growth_rate": r["growth"] or 0,
                "platform_count": r["platform_count"],
            }
            for r in rows
        ]

    # ---------- Hashtags ----------

    def upsert_hashtags(self, tags: list[dict]) -> None:
        now = datetime.utcnow().isoformat()
        with self._lock, self._conn:
            for t in tags:
                for platform in t.get("platforms", [t["platform"]]):
                    tid = f"{t['tag']}|{platform}"
                    self._conn.execute(
                        """
                        INSERT INTO hashtags (id, platform, tag, heat_score,
                            growth_rate, category, created_at, updated_at)
                        VALUES (?,?,?,?,?,?,?,?)
                        ON CONFLICT(id) DO UPDATE SET
                            heat_score=excluded.heat_score,
                            growth_rate=excluded.growth_rate,
                            updated_at=excluded.updated_at
                        """,
                        (
                            tid, platform, t["tag"], t["base_heat"],
                            t["growth_rate"], t.get("category"), now, now,
                        ),
                    )

    def get_hashtag_trends(self, limit: int = 50) -> list[dict]:
        with self._lock:
            rows = self._conn.execute(
                """
                SELECT tag, platform, heat_score, growth_rate, category
                FROM hashtags ORDER BY heat_score DESC LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [dict(r) for r in rows]

    # ---------- Snapshots ----------

    def insert_snapshots(self, snapshots: list[dict]) -> None:
        with self._lock, self._conn:
            self._conn.executemany(
                """
                INSERT INTO trend_snapshots
                    (trend_key, platform, type, timestamp, heat_score,
                     usage_count, growth_rate)
                VALUES (?,?,?,?,?,?,?)
                """,
                [
                    (
                        s["trend_key"], s["platform"], s["type"],
                        s["timestamp"].isoformat()
                        if isinstance(s["timestamp"], datetime)
                        else str(s["timestamp"]),
                        s["heat_score"], s.get("usage_count", 0),
                        s.get("growth_rate", 0),
                    )
                    for s in snapshots
                ],
            )

    def get_growth_rate(self, trend_key: str) -> Optional[float]:
        """Growth Rate = 当前热度 vs 上一快照 (spec #21)。"""
        with self._lock:
            rows = self._conn.execute(
                """
                SELECT heat_score FROM trend_snapshots
                WHERE trend_key = ? ORDER BY timestamp DESC LIMIT 2
                """,
                (trend_key,),
            ).fetchall()
        if len(rows) < 2:
            return None
        prev, curr = rows[1]["heat_score"], rows[0]["heat_score"]
        if prev <= 0:
            return 0.0
        return round((curr - prev) / prev * 100, 1)

    # ---------- Dashboard 聚合 (spec #30 — 只读数据库，绝不写死) ----------

    def dashboard_data(self) -> dict:
        with self._lock:
            platform_rows = self._conn.execute(
                """
                SELECT platform, COUNT(*) AS trend_count,
                       ROUND(AVG(trend_score), 1) AS avg_score,
                       SUM(CASE WHEN trend_status IN ('RISING','HOT') THEN 1
                                ELSE 0 END) AS hot_count
                FROM trends GROUP BY platform
                """
            ).fetchall()

            hot_expressions = self._conn.execute(
                """
                SELECT content, platform, trend_score, growth_rate,
                       trend_status, emotion, style
                FROM trends WHERE type = 'EXPRESSION'
                ORDER BY trend_score DESC LIMIT 10
                """
            ).fetchall()

            lifecycle_rows = self._conn.execute(
                """
                SELECT trend_status, COUNT(*) AS count
                FROM trends GROUP BY trend_status
                """
            ).fetchall()

            emotion_rows = self._conn.execute(
                """
                SELECT emotion FROM trends WHERE type = 'EXPRESSION'
                """
            ).fetchall()

            cross_rows = self._conn.execute(
                """
                SELECT normalized_content, COUNT(DISTINCT platform) AS platforms,
                       MAX(trend_score) AS max_score
                FROM trends GROUP BY normalized_content
                HAVING COUNT(DISTINCT platform) > 1
                ORDER BY platforms DESC, max_score DESC LIMIT 10
                """
            ).fetchall()

        # 情绪分布
        emotion_counter: dict[str, int] = {}
        for row in emotion_rows:
            for e in json.loads(row["emotion"] or "[]"):
                emotion_counter[e] = emotion_counter.get(e, 0) + 1
        emotion_trends = sorted(
            ({"emotion": k, "count": v} for k, v in emotion_counter.items()),
            key=lambda x: -x["count"],
        )[:10]

        return {
            "platforms": {
                r["platform"]: {
                    "trend_count": r["trend_count"],
                    "avg_score": r["avg_score"] or 0,
                    "hot_count": r["hot_count"],
                }
                for r in platform_rows
            },
            "hotExpressions": [
                {
                    "text": r["content"], "platform": r["platform"],
                    "trend_score": r["trend_score"],
                    "growth_rate": r["growth_rate"],
                    "status": r["trend_status"],
                    "emotion": json.loads(r["emotion"] or "[]"),
                    "style": json.loads(r["style"] or "[]"),
                }
                for r in hot_expressions
            ],
            "emotionTrends": emotion_trends,
            "crossPlatformTrends": [
                {
                    "content": r["normalized_content"],
                    "platforms": r["platforms"],
                    "max_score": r["max_score"],
                }
                for r in cross_rows
            ],
            "trendLifecycle": {r["trend_status"]: r["count"] for r in lifecycle_rows},
            "risingMusic": self.get_music_trends(limit=10),
            "risingHashtags": self.get_hashtag_trends(limit=10),
        }

    # ---------- 统计 ----------

    def counts(self) -> dict:
        with self._lock:
            trends = self._conn.execute(
                "SELECT COUNT(*) FROM trends").fetchone()[0]
            music = self._conn.execute(
                "SELECT COUNT(*) FROM music").fetchone()[0]
            hashtags = self._conn.execute(
                "SELECT COUNT(*) FROM hashtags").fetchone()[0]
            snapshots = self._conn.execute(
                "SELECT COUNT(*) FROM trend_snapshots").fetchone()[0]
        return {"trends": trends, "music": music, "hashtags": hashtags,
                "snapshots": snapshots}


def _parse_ts(value: Optional[str]) -> Optional[datetime]:
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value))
    except ValueError:
        return None


# ---------- 单例管理 ----------

_shared: Optional[TrendStore] = None


def get_store(db_path: str = "vibe.db") -> TrendStore:
    global _shared
    if _shared is None:
        _shared = TrendStore(db_path)
    return _shared


def reset_store(db_path: str = ":memory:") -> TrendStore:
    """测试用：重置为全新内存库。"""
    global _shared
    if _shared is not None:
        _shared.close()
    _shared = TrendStore(db_path)
    return _shared
