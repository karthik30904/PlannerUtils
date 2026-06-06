from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field, field_validator


class PlanningStrategy(str, Enum):
    DETERMINISTIC = "deterministic"
    LLM = "llm"
    HYBRID = "hybrid"


class Intent(BaseModel):
    name: str
    labels: list[str] = Field(default_factory=list)
    confidence: float = 1.0
    metadata: dict[str, Any] = Field(default_factory=dict)


class Task(BaseModel):
    id: int
    name: str
    description: str = ""
    parent_id: int | None = None
    dependencies: list[int] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)

    @field_validator("dependencies")
    @classmethod
    def dependencies_are_unique(cls, values: list[int]) -> list[int]:
        return list(dict.fromkeys(values))


class TaskDependency(BaseModel):
    upstream_task_id: int
    downstream_task_id: int


class Plan(BaseModel):
    objective: str
    plan_name: str
    intent: Intent
    tasks: list[Task]
    metadata: dict[str, Any] = Field(default_factory=dict)


class ExecutionGroup(BaseModel):
    group: int
    task_ids: list[int]


class DAG(BaseModel):
    nodes: list[int]
    edges: list[TaskDependency]
    execution_order: list[int]
    execution_groups: list[ExecutionGroup]


class PlanningMetrics(BaseModel):
    planning_latency_ms: float = 0.0
    cache_hit: bool = False
    cache_hit_rate: float = 0.0
    token_usage: int = 0
    planner_strategy_used: PlanningStrategy
    number_of_tasks_generated: int = 0
    dag_generation_time_ms: float = 0.0


class PlanningResult(BaseModel):
    objective: str
    intent: Intent
    plan: Plan
    dag: DAG
    execution_sequence: list[Task]
    metrics: PlanningMetrics

