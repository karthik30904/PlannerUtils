from __future__ import annotations

from dataclasses import dataclass


@dataclass
class MetricsRegistry:
    planning_latency_ms: float = 0.0
    cache_hits: int = 0
    cache_misses: int = 0
    token_usage: int = 0
    tasks_generated: int = 0
    dag_generation_time_ms: float = 0.0

    @property
    def cache_hit_rate(self) -> float:
        total = self.cache_hits + self.cache_misses
        return self.cache_hits / total if total else 0.0
