from __future__ import annotations

import hashlib
import math
import re
from collections import Counter


TOKEN_RE = re.compile(r"[a-z0-9]+")


def normalize_text(text: str) -> str:
    return " ".join(TOKEN_RE.findall(text.lower()))


def stable_hash(text: str) -> str:
    return hashlib.sha256(normalize_text(text).encode("utf-8")).hexdigest()


def keyword_vector(text: str) -> dict[str, float]:
    counts = Counter(TOKEN_RE.findall(text.lower()))
    norm = math.sqrt(sum(value * value for value in counts.values())) or 1.0
    return {key: value / norm for key, value in counts.items()}


def cosine_similarity(left: list[float] | dict[str, float], right: list[float] | dict[str, float]) -> float:
    if isinstance(left, dict) and isinstance(right, dict):
        keys = set(left) | set(right)
        return sum(left.get(key, 0.0) * right.get(key, 0.0) for key in keys)
    left_values = list(left) if not isinstance(left, dict) else list(left.values())
    right_values = list(right) if not isinstance(right, dict) else list(right.values())
    if not left_values or not right_values or len(left_values) != len(right_values):
        return 0.0
    numerator = sum(a * b for a, b in zip(left_values, right_values))
    left_norm = math.sqrt(sum(a * a for a in left_values)) or 1.0
    right_norm = math.sqrt(sum(b * b for b in right_values)) or 1.0
    return numerator / (left_norm * right_norm)
