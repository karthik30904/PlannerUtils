from __future__ import annotations

from planner_component.models.schemas import DAG, Plan


class DAGVisualizer:
    def mermaid(self, plan: Plan, dag: DAG) -> str:
        task_by_id = {task.id: task for task in plan.tasks}
        lines = ["flowchart TD"]
        for task_id in dag.nodes:
            label = task_by_id[task_id].name.replace('"', "'")
            lines.append(f'    T{task_id}["{task_id}. {label}"]')
        for edge in dag.edges:
            lines.append(f"    T{edge.upstream_task_id} --> T{edge.downstream_task_id}")
        return "\n".join(lines)

    def execution_groups(self, dag: DAG) -> str:
        return "\n".join(f"Group {group.group}: {', '.join(map(str, group.task_ids))}" for group in dag.execution_groups)
