from planner_component.providers.base import BaseProvider
from planner_component.planning import LLMPlanner


class FakeProvider(BaseProvider):
    def generate(self, prompt: str, **kwargs: object) -> str:
        return '{"plan_name":"Cloud Pricing Comparison","intent":{"name":"research + comparison","labels":["research","comparison"]},"tasks":[{"id":1,"name":"Collect Azure Pricing","dependencies":[]},{"id":2,"name":"Collect AWS Pricing","dependencies":[]},{"id":3,"name":"Compare Pricing","dependencies":[1,2]}]}'

    def embeddings(self, texts: list[str], **kwargs: object) -> list[list[float]]:
        return [[1.0] for _ in texts]


def test_llm_planner_parses_provider_json() -> None:
    plan = LLMPlanner(FakeProvider()).create_plan("Analyze Azure pricing and compare with AWS")

    assert plan.plan_name == "Cloud Pricing Comparison"
    assert plan.tasks[2].dependencies == [1, 2]
