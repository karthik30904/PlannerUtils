from __future__ import annotations

from planner_component.models.schemas import Intent, Plan, Task
from planner_component.planning.base import BasePlannerStrategy
from planner_component.planning.intent_classifier import IntentClassifier
from planner_component.providers.base import BaseProvider
from planner_component.utils.retry import retry


class LLMPlanner(BasePlannerStrategy):
    def __init__(self, provider: BaseProvider, *, intent_classifier: IntentClassifier | None = None) -> None:
        self.provider = provider
        self.intent_classifier = intent_classifier or IntentClassifier()

    def create_plan(self, objective: str) -> Plan:
        prompt = self._prompt(objective)
        payload = retry(lambda: self.provider.generate_json(prompt), attempts=self.provider.retries + 1)
        intent = Intent.model_validate(payload.get("intent") or self.intent_classifier.classify(objective).model_dump())
        raw_tasks = payload.get("tasks", [])
        tasks = [
            Task(
                id=int(item.get("id", index)),
                name=str(item["name"]),
                description=str(item.get("description", "")),
                parent_id=item.get("parent_id"),
                dependencies=[int(dep) for dep in item.get("dependencies", [])],
                metadata=dict(item.get("metadata", {})),
            )
            for index, item in enumerate(raw_tasks, start=1)
        ]
        return Plan(
            objective=objective,
            plan_name=str(payload.get("plan_name") or "LLM Generated Plan"),
            intent=intent,
            tasks=tasks,
            metadata={"source": "llm"},
        )

    def _prompt(self, objective: str) -> str:
        return (
            "Create a planning-only task decomposition for an AI agent objective. "
            "Do not execute tasks. Return only JSON with keys plan_name, intent, tasks. "
            "Each task must have id, name, description, dependencies, and optional parent_id. "
            "Dependencies must reference earlier task ids and form a DAG.\n\n"
            f"Objective: {objective}"
        )
