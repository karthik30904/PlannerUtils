from __future__ import annotations

from planner_component.cache.base import BasePlanCache
from planner_component.models.schemas import Plan
from planner_component.utils.text import stable_hash


class RedisPlanCache(BasePlanCache):
    """Redis-backed exact-match cache with optional semantic fallback delegated by callers."""

    def __init__(self, *, redis_url: str = "redis://localhost:6379/0", prefix: str = "planner:plan:") -> None:
        try:
            import redis
        except ImportError as exc:
            raise RuntimeError("Install planner-component[redis] to use RedisPlanCache.") from exc
        self.client = redis.Redis.from_url(redis_url)
        self.prefix = prefix
        self.hits = 0
        self.misses = 0

    def get(self, objective: str, embedding: list[float] | None = None) -> Plan | None:
        raw = self.client.get(self.prefix + stable_hash(objective))
        if raw is None:
            self.misses += 1
            return None
        self.hits += 1
        return Plan.model_validate_json(raw)

    def set(self, objective: str, plan: Plan, embedding: list[float] | None = None) -> None:
        self.client.set(self.prefix + stable_hash(objective), plan.model_dump_json())
