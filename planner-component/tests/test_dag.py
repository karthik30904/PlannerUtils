import pytest

from planner_component.dag import DAGBuilder, DAGValidationError
from planner_component.models import Task


def test_dag_execution_groups_identify_parallel_tasks() -> None:
    dag, _ = DAGBuilder().build(
        [
            Task(id=1, name="Collect Azure"),
            Task(id=2, name="Collect AWS"),
            Task(id=3, name="Compare", dependencies=[1, 2]),
            Task(id=4, name="Report", dependencies=[3]),
        ]
    )

    assert dag.execution_order == [1, 2, 3, 4]
    assert [group.task_ids for group in dag.execution_groups] == [[1, 2], [3], [4]]


def test_dag_rejects_cycles() -> None:
    with pytest.raises(DAGValidationError):
        DAGBuilder().build(
            [
                Task(id=1, name="A", dependencies=[2]),
                Task(id=2, name="B", dependencies=[1]),
            ]
        )
