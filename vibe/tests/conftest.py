"""pytest 共享 fixture：内存 TrendStore（每次测试重置）。"""

import pytest

from vibe.database.store import reset_store
from vibe.trend_engine.pipeline import ensure_seeded


@pytest.fixture
def store():
    s = reset_store(":memory:")
    ensure_seeded(s)
    yield s
    s.close()
