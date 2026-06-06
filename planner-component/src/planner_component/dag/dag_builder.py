from __future__ import annotations

import time
from collections import defaultdict, deque

from planner_component.models.schemas import DAG, ExecutionGroup, Task, TaskDependency


class DAGValidationError(ValueError):
    """Raised when tasks cannot form a valid DAG."""


class DAGBuilder:
    def build(self, tasks: list[Task]) -> tuple[DAG, float]:
        started = time.perf_counter()
        task_ids = {task.id for task in tasks}
        if len(task_ids) != len(tasks):
            raise DAGValidationError("Task ids must be unique.")
        adjacency: dict[int, list[int]] = defaultdict(list)
        indegree = {task.id: 0 for task in tasks}
        edges: list[TaskDependency] = []
        for task in tasks:
            for dependency in task.dependencies:
                if dependency not in task_ids:
                    raise DAGValidationError(f"Task {task.id} depends on unknown task {dependency}.")
                if dependency == task.id:
                    raise DAGValidationError(f"Task {task.id} cannot depend on itself.")
                adjacency[dependency].append(task.id)
                indegree[task.id] += 1
                edges.append(TaskDependency(upstream_task_id=dependency, downstream_task_id=task.id))
        execution_order = self._topological_sort(indegree, adjacency)
        groups = self._execution_groups(tasks, adjacency)
        elapsed_ms = (time.perf_counter() - started) * 1000
        return DAG(nodes=sorted(task_ids), edges=edges, execution_order=execution_order, execution_groups=groups), elapsed_ms

    def _topological_sort(self, indegree: dict[int, int], adjacency: dict[int, list[int]]) -> list[int]:
        queue = deque(sorted(task_id for task_id, degree in indegree.items() if degree == 0))
        order: list[int] = []
        indegree = dict(indegree)
        while queue:
            task_id = queue.popleft()
            order.append(task_id)
            for downstream in sorted(adjacency.get(task_id, [])):
                indegree[downstream] -= 1
                if indegree[downstream] == 0:
                    queue.append(downstream)
        if len(order) != len(indegree):
            raise DAGValidationError("Task dependencies contain a cycle.")
        return order

    def _execution_groups(self, tasks: list[Task], adjacency: dict[int, list[int]]) -> list[ExecutionGroup]:
        remaining = {task.id: set(task.dependencies) for task in tasks}
        completed: set[int] = set()
        groups: list[ExecutionGroup] = []
        group_number = 1
        while remaining:
            ready = sorted(task_id for task_id, deps in remaining.items() if deps <= completed)
            if not ready:
                raise DAGValidationError("Task dependencies contain a cycle.")
            groups.append(ExecutionGroup(group=group_number, task_ids=ready))
            completed.update(ready)
            for task_id in ready:
                remaining.pop(task_id, None)
            group_number += 1
        return groups
