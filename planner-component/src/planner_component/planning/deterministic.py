from __future__ import annotations

from planner_component.models.schemas import Intent, Plan, Task
from planner_component.planning.base import BasePlannerStrategy
from planner_component.planning.intent_classifier import IntentClassifier
from planner_component.planning.templates import WorkflowTemplateRegistry


class DeterministicPlanner(BasePlannerStrategy):
    def __init__(
        self,
        *,
        intent_classifier: IntentClassifier | None = None,
        templates: WorkflowTemplateRegistry | None = None,
    ) -> None:
        self.intent_classifier = intent_classifier or IntentClassifier()
        self.templates = templates or WorkflowTemplateRegistry()

    def create_plan(self, objective: str) -> Plan:
        intent = self.intent_classifier.classify(objective)
        plan = self.templates.create_plan(objective, intent)
        if plan is not None:
            return plan
        return Plan(
            objective=objective,
            plan_name="General Planning Plan",
            intent=intent,
            tasks=[
                Task(id=1, name="Clarify objective and success criteria"),
                Task(id=2, name="Break objective into workstreams", dependencies=[1]),
                Task(id=3, name="Sequence dependent work", dependencies=[2]),
                Task(id=4, name="Prepare final plan artifact", dependencies=[3]),
            ],
        )
