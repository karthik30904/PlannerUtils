from planner_component import Planner


def main() -> None:
    planner = Planner(strategy="hybrid")
    result = planner.create_plan("Analyze Azure pricing and compare with AWS")
    print(result.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
