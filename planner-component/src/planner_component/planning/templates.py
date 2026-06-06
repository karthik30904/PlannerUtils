from __future__ import annotations

from planner_component.models.schemas import Intent, Plan, Task


class WorkflowTemplateRegistry:
    def create_plan(self, objective: str, intent: Intent) -> Plan | None:
        labels = set(intent.labels)
        if {"research", "comparison"} <= labels:
            return self._plan(
                objective,
                "Research Comparison Plan",
                intent,
                [
                    ("Collect first subject data", []),
                    ("Collect second subject data", []),
                    ("Normalize comparison criteria", [1, 2]),
                    ("Compare findings", [3]),
                    ("Generate final report", [4]),
                ],
            )
        if "research" in labels:
            return self._plan(
                objective,
                "Research Plan",
                intent,
                [
                    ("Define research scope", []),
                    ("Gather reliable source material", [1]),
                    ("Analyze patterns and evidence", [2]),
                    ("Synthesize findings", [3]),
                    ("Prepare final brief", [4]),
                ],
            )
        if "coding" in labels:
            return self._plan(
                objective,
                "Coding Plan",
                intent,
                [
                    ("Inspect existing code and requirements", []),
                    ("Design implementation approach", [1]),
                    ("Implement changes", [2]),
                    ("Add or update tests", [3]),
                    ("Run validation", [4]),
                ],
            )
        if "travel_planning" in labels:
            return self._plan(
                objective,
                "Travel Planning Plan",
                intent,
                [
                    ("Capture travel constraints", []),
                    ("Research destinations and logistics", [1]),
                    ("Build itinerary options", [2]),
                    ("Estimate costs and risks", [3]),
                    ("Finalize recommended itinerary", [4]),
                ],
            )
        if "data_analysis" in labels:
            return self._plan(
                objective,
                "Data Analysis Plan",
                intent,
                [
                    ("Identify data sources", []),
                    ("Profile and clean data", [1]),
                    ("Run analysis", [2]),
                    ("Create visual summaries", [3]),
                    ("Document conclusions", [4]),
                ],
            )
        return None

    def _plan(self, objective: str, name: str, intent: Intent, items: list[tuple[str, list[int]]]) -> Plan:
        tasks = [Task(id=index, name=task_name, dependencies=dependencies) for index, (task_name, dependencies) in enumerate(items, start=1)]
        return Plan(objective=objective, plan_name=name, intent=intent, tasks=tasks)
