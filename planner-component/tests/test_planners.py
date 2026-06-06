from planner_component import Planner
from planner_component.models import PlanningStrategy
from planner_component.planning import DeterministicPlanner


def test_deterministic_comparison_plan() -> None:
    plan = DeterministicPlanner().create_plan("Analyze Azure pricing and compare with AWS")

    assert "comparison" in plan.intent.labels
    assert plan.tasks[-1].dependencies


def test_planner_facade_returns_execution_sequence() -> None:
    result = Planner(strategy="hybrid").create_plan("Create a market research report for electric vehicles in India")

    assert result.metrics.planner_strategy_used == PlanningStrategy.HYBRID
    assert len(result.execution_sequence) == len(result.plan.tasks)
    assert result.dag.execution_groups
