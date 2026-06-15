from __future__ import annotations

import os

from pydantic import BaseModel, Field

from planner_component.models.schemas import PlanningStrategy


def _env_provider() -> str | None:
    value = os.getenv("PLANNER_PROVIDER", "ollama")
    return value or None


def _env_model() -> str | None:
    value = os.getenv("PLANNER_MODEL", "qwen2.5:14b")
    return value or None


def _env_strategy() -> PlanningStrategy:
    return PlanningStrategy(os.getenv("PLANNER_STRATEGY", "hybrid"))


def _env_timeout() -> float:
    return float(os.getenv("PLANNER_TIMEOUT", "30"))


def _env_retries() -> int:
    return int(os.getenv("PLANNER_RETRIES", "2"))


class PlannerSettings(BaseModel):
    provider: str | None = Field(default_factory=_env_provider)
    model: str | None = Field(default_factory=_env_model)
    strategy: PlanningStrategy = Field(default_factory=_env_strategy)
    timeout: float = Field(default_factory=_env_timeout)
    retries: int = Field(default_factory=_env_retries)
