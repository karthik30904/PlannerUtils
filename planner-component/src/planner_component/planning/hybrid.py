from __future__ import annotations

from planner_component.cache.base import BasePlanCache
from planner_component.models.schemas import Plan
from planner_component.planning.base import BasePlannerStrategy
from planner_component.planning.deterministic import DeterministicPlanner
from planner_component.planning.intent_classifier import IntentClassifier
from planner_component.planning.llm import LLMPlanner
from planner_component.planning.templates import WorkflowTemplateRegistry
from planner_component.providers.base import BaseProvider


class HybridPlanner(BasePlannerStrategy):
    def __init__(
        self,
        *,
        cache: BasePlanCache,
        provider: BaseProvider | None = None,
        deterministic_planner: DeterministicPlanner | None = None,
        intent_classifier: IntentClassifier | None = None,
        templates: WorkflowTemplateRegistry | None = None,
    ) -> None:
        self.cache = cache
        self.provider = provider
        self.intent_classifier = intent_classifier or IntentClassifier()
        self.templates = templates or WorkflowTemplateRegistry()
        self.deterministic_planner = deterministic_planner or DeterministicPlanner(
            intent_classifier=self.intent_classifier,
            templates=self.templates,
        )

    def create_plan(self, objective: str) -> Plan:
        cached = self.cache.get(objective)
        if cached is not None:
            return cached
        intent = self.intent_classifier.classify(objective)
        templated = self.templates.create_plan(objective, intent)
        if templated is not None:
            self.cache.set(objective, templated)
            return templated
        if self.provider is not None:
            plan = LLMPlanner(self.provider, intent_classifier=self.intent_classifier).create_plan(objective)
        else:
            plan = self.deterministic_planner.create_plan(objective)
        self.cache.set(objective, plan)
        return plan
