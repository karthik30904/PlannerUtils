from __future__ import annotations

from planner_component.models.schemas import Plan, Task


class TaskDecomposer:
    """Normalize plan tasks into small, dependency-aware units."""

    def decompose(self, plan: Plan) -> Plan:
        normalized: list[Task] = []
        for index, task in enumerate(plan.tasks, start=1):
            task_id = task.id or index
            normalized.append(
                task.model_copy(
                    update={
                        "id": task_id,
                        "name": task.name.strip(),
                        "description": task.description.strip(),
                        "dependencies": sorted(set(task.dependencies)),
                    }
                )
            )
        return plan.model_copy(update={"tasks": normalized})
