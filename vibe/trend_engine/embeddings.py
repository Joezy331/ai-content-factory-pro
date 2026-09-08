"""Embedding 层 — 本地零依赖向量 + 可替换接口 (spec #24)。

LocalHashEmbedder: 词袋 + 字符 n-gram 哈希向量，余弦相似度。
无 AI_API_KEY 时使用；接入真实 Embedding API / pgvector 时只需
实现 EmbeddingProvider 接口并替换，Trend Engine 不受影响。
"""

from __future__ import annotations

import hashlib
import math
import re
from abc import ABC, abstractmethod
from collections import Counter
from typing import Sequence

_DIM = 256


class EmbeddingProvider(ABC):
    @abstractmethod
    def embed(self, text: str) -> list[float]:
        """文本 → 归一化向量。"""

    def similarity(self, a: str, b: str) -> float:
        return cosine(self.embed(a), self.embed(b))


class LocalHashEmbedder(EmbeddingProvider):
    """词 + 字符 bigram 哈希嵌入。对中文表达的去重/聚类效果足够，且完全离线。"""

    def __init__(self, dim: int = _DIM):
        self.dim = dim

    def _tokens(self, text: str) -> list[str]:
        text = text.lower()
        words = re.findall(r"[a-z0-9\u4e00-\u9fff]+", text)
        grams: list[str] = []
        for w in words:
            grams.append(w)
            for i in range(len(w) - 1):
                grams.append(w[i : i + 2])  # 字符 bigram（中文关键）
        return grams

    def embed(self, text: str) -> list[float]:
        vec = [0.0] * self.dim
        counts = Counter(self._tokens(text))
        for token, weight in counts.items():
            digest = hashlib.md5(token.encode("utf-8")).digest()
            idx = int.from_bytes(digest[:4], "big") % self.dim
            sign = 1.0 if digest[4] % 2 == 0 else -1.0
            vec[idx] += sign * (1.0 + math.log(weight))
        norm = math.sqrt(sum(v * v for v in vec)) or 1.0
        return [v / norm for v in vec]


def cosine(a: Sequence[float], b: Sequence[float]) -> float:
    if not a or not b:
        return 0.0
    n = min(len(a), len(b))
    dot = sum(x * y for x, y in zip(a[:n], b[:n]))
    na = math.sqrt(sum(x * x for x in a[:n])) or 1.0
    nb = math.sqrt(sum(x * x for x in b[:n])) or 1.0
    return dot / (na * nb)


_default = LocalHashEmbedder()


def embed(text: str) -> list[float]:
    return _default.embed(text)


def similarity(a: Sequence[float], b: Sequence[float]) -> float:
    return cosine(a, b)


def text_similarity(a: str, b: str) -> float:
    return _default.similarity(a, b)
