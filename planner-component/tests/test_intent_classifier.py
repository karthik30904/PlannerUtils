from planner_component.planning.intent_classifier import IntentClassifier


def test_intent_classifier_handles_punctuation() -> None:
    intent = IntentClassifier().classify("Write a report.")

    assert intent.labels == ["report_generation"]
    assert intent.name == "report_generation"
