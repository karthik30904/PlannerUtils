# Planner Component Explanation

## 1. Architecture Overview

`planner_component` is a planning brain that sits before an agent orchestrator. It accepts an objective, identifies intent, creates a plan, decomposes work into tasks, validates dependencies, generates a DAG, and returns execution ordering. It deliberately never executes tasks.

```mermaid
flowchart TD
    A[User Objective] --> B[Planner Facade]
    B --> C[Intent Classification]
    C --> D{Strategy}
    D --> E[Deterministic Templates]
    D --> F[LLM Planner]
    D --> G[Hybrid Planner]
    G --> H[Plan Cache]
    E --> I[Task Decomposition]
    F --> I
    H --> I
    I --> J[DAG Builder]
    J --> K[Execution Groups]
    K --> L[Planning Result]
```

## 2. Design Decisions

The package uses clean architecture boundaries: `core` coordinates, `planning` owns strategies, `providers` owns model access, `cache` owns reuse, `dag` owns graph correctness, and `models` defines contracts. Pydantic v2 models make outputs easy to validate, serialize, and pass to downstream systems.

## 3. Why Hybrid Planning

Hybrid planning is the default because enterprise systems need predictable latency and cost. It first checks cache, then known workflow templates, then classification, and only calls an LLM when rules cannot confidently cover the objective.

## 4. Cost Optimization Strategy

The main cost controls are deterministic templates, semantic cache reuse, optional provider injection, retry limits, and structured metrics. LLM calls are reserved for novel objectives.

## 5. Planning Workflow

Objective -> intent -> selected strategy -> plan -> normalized task list. Deterministic plans use workflow templates for research, comparison, coding, report generation, travel, and data analysis. LLM plans must return strict JSON.

## 6. Decomposition Workflow

The decomposer normalizes identifiers, trims task names and descriptions, deduplicates dependencies, and keeps parent-child metadata available for agent orchestrators.

## 7. DAG Workflow

The DAG builder validates unique task ids, rejects unknown dependencies, rejects self-dependencies, detects cycles, computes topological order, and identifies parallel execution groups.

## 8. Cache Workflow

`InMemoryPlanCache` supports exact hash lookup and keyword-vector semantic reuse. `RedisPlanCache` supports shared exact reuse for distributed deployments. Provider embeddings can be passed into caches by advanced callers.

## 9. Azure OpenAI Integration

Set `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_DEPLOYMENT`, and `AZURE_OPENAI_API_VERSION`. Then use `Planner(provider="azure_openai", strategy="llm")`.

## 10. AWS Bedrock Integration

Set `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_REGION`, and optionally `BEDROCK_MODEL_ID`. Claude message payloads are supported through `BedrockProvider`.

## 11. Ollama Integration

Local development defaults to `OLLAMA_BASE_URL=http://localhost:11434` and model `qwen2.5:14b`. Use `Planner(provider="ollama", model="qwen2.5:14b")`.

## 12. Chainlit Walkthrough

`examples/chainlit_app.py` displays the objective, intent, plan, task decomposition, dependency analysis, DAG, execution groups, and final JSON output as separate UI stages.

## 13. Extension Guide

Add a new provider by subclassing `BaseProvider` and implementing `generate`, `generate_json` if needed, and `embeddings`. Add new deterministic workflows by extending `WorkflowTemplateRegistry`. Add cache backends by implementing `BasePlanCache`.

## 14. Enterprise Adoption Guide

Start with hybrid planning and in-memory cache for development. Move to Redis cache for shared deployments. Inject approved cloud providers only behind environment-managed credentials. Track metrics for latency, cache hit rate, token usage, selected strategy, task count, and DAG build time.

## 15. Sequence Diagrams

```mermaid
sequenceDiagram
    participant U as User
    participant P as Planner
    participant C as Cache
    participant T as Templates
    participant L as LLM Provider
    participant D as DAG Builder
    U->>P: create_plan(objective)
    P->>C: get(objective)
    alt cache hit
        C-->>P: plan
    else cache miss
        P->>T: create_plan(objective, intent)
        alt template miss
            P->>L: generate_json(prompt)
            L-->>P: plan json
        end
        P->>C: set(objective, plan)
    end
    P->>D: build(tasks)
    D-->>P: DAG and execution groups
    P-->>U: PlanningResult
```

## 16. Class Diagrams

```mermaid
classDiagram
    class Planner {
      +create_plan(objective)
      +acreate_plan(objective)
    }
    class BaseProvider {
      +generate(prompt)
      +generate_json(prompt)
      +embeddings(texts)
    }
    class BasePlanCache {
      +get(objective)
      +set(objective, plan)
    }
    Planner --> BaseProvider
    Planner --> BasePlanCache
    Planner --> DAGBuilder
    Planner --> TaskDecomposer
```

## 17. End-to-End Lifecycle

An objective enters the planner, is classified, resolved by cache/template/LLM, normalized, validated as a DAG, grouped for possible parallel execution, emitted with metrics, and handed to a downstream executor.

## 18. Future Roadmap

Future work can add vector database caches, richer ontology-based intent classification, plan versioning, policy-constrained planning, human approval checkpoints, and OpenTelemetry exporters.
