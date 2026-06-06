# planner-component

Reusable planning and decomposition engine for AI agents. The component accepts an objective and returns intent, plan, atomic tasks, dependencies, a validated DAG, and execution order. It does not execute tasks.

## Install

```bash
pip install planner-component
```

For local development in this workspace:

```bash
uv sync
uv run pytest packages/planner-component/tests
```

## Quick Start

```python
from planner_component import Planner

planner = Planner(
    provider="ollama",
    model="qwen2.5:14b",
    strategy="hybrid",
)

result = planner.create_plan("Analyze Azure pricing and compare with AWS")
print(result.plan.plan_name)
print(result.dag.execution_groups)
```

## Strategies

- `deterministic`: template and rule based, with no LLM calls.
- `llm`: delegates dynamic planning to a configured provider.
- `hybrid`: default enterprise path: cache, templates, intent classification, optional LLM fallback, cache store.

## Chainlit Demo

```bash
uv run chainlit run packages/planner-component/examples/chainlit_app.py
```
