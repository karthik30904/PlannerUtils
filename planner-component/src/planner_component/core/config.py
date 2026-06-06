from __future__ import annotations

import os

from pydantic import BaseModel

from planner_component.models.schemas import PlanningStrategy


class PlannerSettings(BaseModel):
    provider: str | None = os.getenv("PLANNER_PROVIDER", "ollama")
    model: str | None = os.getenv("PLANNER_MODEL", "qwen2.5:14b")
    strategy: PlanningStrategy = PlanningStrategy(os.getenv("PLANNER_STRATEGY", "hybrid"))
    timeout: float = float(os.getenv("PLANNER_TIMEOUT", "30"))
    retries: int = int(os.getenv("PLANNER_RETRIES", "2"))
