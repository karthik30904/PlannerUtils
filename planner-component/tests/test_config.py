from planner_component.core.config import PlannerSettings
from planner_component.models import PlanningStrategy


def test_planner_settings_reads_environment_at_instantiation(monkeypatch) -> None:
    monkeypatch.setenv("PLANNER_PROVIDER", "openai")
    monkeypatch.setenv("PLANNER_MODEL", "gpt-4o-mini")
    monkeypatch.setenv("PLANNER_STRATEGY", "deterministic")
    monkeypatch.setenv("PLANNER_TIMEOUT", "12.5")
    monkeypatch.setenv("PLANNER_RETRIES", "5")

    settings = PlannerSettings()

    assert settings.provider == "openai"
    assert settings.model == "gpt-4o-mini"
    assert settings.strategy == PlanningStrategy.DETERMINISTIC
    assert settings.timeout == 12.5
    assert settings.retries == 5
