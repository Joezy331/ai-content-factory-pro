"""VIBE API 端点测试 (PHASE 7) — 用内存库，避免落盘。"""

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from vibe.api.routes import router
from vibe.database.store import reset_store
from vibe.trend_engine.pipeline import ensure_seeded


@pytest.fixture
def client(monkeypatch):
    mem = reset_store(":memory:")
    ensure_seeded(mem)
    import vibe.database.store as st
    # get_store() 读取模块级 _shared，直接注入内存库
    st._shared = mem
    app = FastAPI()
    app.include_router(router)
    return TestClient(app)


def test_health(client):
    r = client.get("/api/vibe/health")
    assert r.status_code == 200
    body = r.json()
    assert "mock_mode" in body
    assert "providers" in body


def test_expressions(client):
    r = client.get("/api/trends/expressions")
    assert r.status_code == 200
    assert r.json()["count"] > 0


def test_music_and_hashtags(client):
    assert client.get("/api/trends/music").status_code == 200
    assert client.get("/api/trends/hashtags").status_code == 200


def test_dashboard(client):
    r = client.get("/api/dashboard")
    assert r.status_code == 200
    assert "platforms" in r.json()


def test_analyze_photo(client):
    r = client.post(
        "/api/analyze-photo",
        files={"file": ("p.jpg", b"fake-image-bytes", "image/jpeg")},
        data={"intent": "海边旅行", "platform": ""},
    )
    assert r.status_code == 200
    body = r.json()
    assert "photo_profile" in body
    assert body["photo_profile"]["scene"]  # 启发式至少给出 scene


def test_recommendations_no_photo(client):
    r = client.post(
        "/api/recommendations",
        data={"intent": "冷感一点，不要太俗", "platform": ""},
    )
    assert r.status_code == 200
    recs = r.json()["recommendations"]
    assert 1 <= len(recs) <= 5
    for o in recs:
        assert o["expression_text"]


def test_recommendations_with_photo(client):
    r = client.post(
        "/api/recommendations",
        files={"file": ("p.jpg", b"another-fake-image", "image/jpeg")},
        data={"intent": "城市胶片感", "platform": ""},
    )
    assert r.status_code == 200
    assert len(r.json()["recommendations"]) > 0


def test_refresh(client):
    r = client.post("/api/trends/refresh")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"
