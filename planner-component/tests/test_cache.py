from planner_component.cache import InMemoryPlanCache
from planner_component.models import Intent, Plan, Task


def test_in_memory_cache_reuses_semantically_similar_plan() -> None:
    cache = InMemoryPlanCache(similarity_threshold=0.5)
    plan = Plan(objective="Analyze cloud pricing", plan_name="Cloud Plan", intent=Intent(name="research"), tasks=[Task(id=1, name="Research")])

    cache.set("Analyze Azure cloud pricing", plan)

    assert cache.get("Analyze AWS cloud pricing") == plan
    assert cache.hit_rate == 1.0
