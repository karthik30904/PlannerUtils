from __future__ import annotations

from planner_component.models.schemas import Intent


class IntentClassifier:
    KEYWORDS = {
        "research": {"research", "analyze", "investigate", "market", "pricing", "trend"},
        "comparison": {"compare", "comparison", "versus", "vs", "benchmark"},
        "coding": {"code", "implement", "debug", "build", "refactor", "test"},
        "summarization": {"summarize", "summary", "extract", "condense"},
        "report_generation": {"report", "document", "presentation", "write"},
        "travel_planning": {"travel", "trip", "itinerary", "hotel", "flight"},
        "data_analysis": {"data", "dataset", "chart", "metrics", "dashboard"},
    }

    def classify(self, objective: str) -> Intent:
        tokens = set(objective.lower().replace("/", " ").replace("-", " ").split())
        labels = [label for label, keywords in self.KEYWORDS.items() if tokens & keywords]
        if not labels:
            labels = ["general_planning"]
        return Intent(name=" + ".join(labels), labels=labels, confidence=0.75 if labels == ["general_planning"] else 0.9)
