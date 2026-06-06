from __future__ import annotations

from dataclasses import dataclass

from planner_component.cache.base import BasePlanCache
from planner_component.models.schemas import Plan
from planner_component.utils.text import cosine_similarity, keyword_vector, stable_hash


@dataclass
class CacheEntry:
    objective: str
    plan: Plan
    vector: list[float] | dict[str, float]


class InMemoryPlanCache(BasePlanCache):
    def __init__(self, *, similarity_threshold: float = 0.92) -> None:
        self.similarity_threshold = similarity_threshold
        self._store: dict[str, CacheEntry] = {}
        self.hits = 0
        self.misses = 0

    def get(self, objective: str, embedding: list[float] | None = None) -> Plan | None:
        key = stable_hash(objective)
        if key in self._store:
            self.hits += 1
            return self._store[key].plan
        query_vector = embedding or keyword_vector(objective)
        for entry in self._store.values():
            if cosine_similarity(query_vector, entry.vector) >= self.similarity_threshold:
                self.hits += 1
                return entry.plan
        self.misses += 1
        return None

    def set(self, objective: str, plan: Plan, embedding: list[float] | None = None) -> None:
        self._store[stable_hash(objective)] = CacheEntry(
            objective=objective,
            plan=plan,
            vector=embedding or keyword_vector(objective),
        )
