from __future__ import annotations

import time
from typing import Any

from planner_component.cache.base import BasePlanCache
from planner_component.cache.in_memory import InMemoryPlanCache
from planner_component.dag.dag_builder import DAGBuilder
from planner_component.decomposition.task_decomposer import TaskDecomposer
from planner_component.models.schemas import PlanningMetrics, PlanningResult, PlanningStrategy, Task
from planner_component.planning.deterministic import DeterministicPlanner
from planner_component.planning.hybrid import HybridPlanner
from planner_component.planning.llm import LLMPlanner
from planner_component.providers.base import BaseProvider
from planner_component.providers.factory import provider_factory
from planner_component.telemetry.logger import StructuredLogger


class Planner:
    """Facade for intent classification, planning, decomposition, DAG generation, and ordering."""

    def __init__(
        self,
        *,
        provider: str | BaseProvider | None = None,
        model: str | None = None,
        strategy: str | PlanningStrategy = PlanningStrategy.HYBRID,
        cache: BasePlanCache | None = None,
        logger: StructuredLogger | None = None,
        **provider_kwargs: Any,
    ) -> None:
        self.strategy = PlanningStrategy(strategy)
        if model is not None:
            provider_kwargs.setdefault("model", model)
        self.provider = provider_factory(provider, **provider_kwargs) if provider else None
        self.cache = cache or InMemoryPlanCache()
        self.decomposer = TaskDecomposer()
        self.dag_builder = DAGBuilder()
        self.logger = logger or StructuredLogger()

    def create_plan(self, objective: str) -> PlanningResult:
        started = time.perf_counter()
        cache_hits_before = self.cache.hits
        plan = self._strategy().create_plan(objective)
        plan = self.decomposer.decompose(plan)
        dag, dag_ms = self.dag_builder.build(plan.tasks)
        task_by_id = {task.id: task for task in plan.tasks}
        execution_sequence: list[Task] = [task_by_id[task_id] for task_id in dag.execution_order]
        cache_hit = self.cache.hits > cache_hits_before
        latency_ms = (time.perf_counter() - started) * 1000
        metrics = PlanningMetrics(
            planning_latency_ms=latency_ms,
            cache_hit=cache_hit,
            cache_hit_rate=self.cache.hit_rate,
            token_usage=int(plan.metadata.get("token_usage", 0)),
            planner_strategy_used=self.strategy,
            number_of_tasks_generated=len(plan.tasks),
            dag_generation_time_ms=dag_ms,
        )
        result = PlanningResult(
            objective=objective,
            intent=plan.intent,
            plan=plan,
            dag=dag,
            execution_sequence=execution_sequence,
            metrics=metrics,
        )
        self.logger.info(
            "plan_created",
            strategy=self.strategy.value,
            tasks=len(plan.tasks),
            cache_hit=cache_hit,
            planning_latency_ms=round(latency_ms, 3),
        )
        return result

    async def acreate_plan(self, objective: str) -> PlanningResult:
        import asyncio

        return await asyncio.to_thread(self.create_plan, objective)

    def _strategy(self) -> DeterministicPlanner | LLMPlanner | HybridPlanner:
        if self.strategy is PlanningStrategy.DETERMINISTIC:
            return DeterministicPlanner()
        if self.strategy is PlanningStrategy.LLM:
            if self.provider is None:
                raise ValueError("LLM strategy requires a provider.")
            return LLMPlanner(self.provider)
        return HybridPlanner(cache=self.cache, provider=self.provider)
