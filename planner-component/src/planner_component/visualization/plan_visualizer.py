from __future__ import annotations

from planner_component.models.schemas import Plan


class PlanVisualizer:
    def task_tree(self, plan: Plan) -> str:
        lines = [f"# {plan.plan_name}", f"Objective: {plan.objective}", ""]
        for task in plan.tasks:
            deps = f" deps={task.dependencies}" if task.dependencies else ""
            parent = f" parent={task.parent_id}" if task.parent_id else ""
            lines.append(f"- [{task.id}] {task.name}{deps}{parent}")
        return "\n".join(lines)
