from __future__ import annotations

import chainlit as cl

from planner_component import Planner
from planner_component.visualization import DAGVisualizer, PlanVisualizer


planner = Planner(strategy="hybrid")
plan_visualizer = PlanVisualizer()
dag_visualizer = DAGVisualizer()


@cl.on_message
async def main(message: cl.Message) -> None:
    result = await planner.acreate_plan(message.content)
    await cl.Message(content=f"## Intent\n{result.intent.name}\n\nLabels: {', '.join(result.intent.labels)}").send()
    await cl.Message(content=f"## Plan\n{plan_visualizer.task_tree(result.plan)}").send()
    dependencies = "\n".join(
        f"- Task {edge.downstream_task_id} depends on Task {edge.upstream_task_id}" for edge in result.dag.edges
    ) or "No dependencies."
    await cl.Message(content=f"## Dependency Analysis\n{dependencies}").send()
    await cl.Message(content=f"## DAG\n```mermaid\n{dag_visualizer.mermaid(result.plan, result.dag)}\n```").send()
    await cl.Message(content=f"## Execution Groups\n{dag_visualizer.execution_groups(result.dag)}").send()
    await cl.Message(content=f"## Final Plan\n```json\n{result.model_dump_json(indent=2)}\n```").send()
