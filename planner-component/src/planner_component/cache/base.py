from __future__ import annotations

import abc

from planner_component.models.schemas import Plan


class BasePlanCache(abc.ABC):
    hits: int
    misses: int

    @abc.abstractmethod
    def get(self, objective: str, embedding: list[float] | None = None) -> Plan | None:
        """Return an exact or semantically similar cached plan."""

    @abc.abstractmethod
    def set(self, objective: str, plan: Plan, embedding: list[float] | None = None) -> None:
        """Store a plan in cache."""

    @property
    def hit_rate(self) -> float:
        total = self.hits + self.misses
        return self.hits / total if total else 0.0
