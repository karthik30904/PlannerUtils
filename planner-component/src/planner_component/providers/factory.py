from __future__ import annotations

from typing import Any

from planner_component.providers.azure_openai import AzureOpenAIProvider
from planner_component.providers.base import BaseProvider
from planner_component.providers.bedrock import BedrockProvider
from planner_component.providers.ollama import OllamaProvider
from planner_component.providers.openai_provider import OpenAIProvider


def provider_factory(name: str | BaseProvider | None = None, **kwargs: Any) -> BaseProvider | None:
    if isinstance(name, BaseProvider) or name is None:
        return name
    normalized = name.lower().replace("-", "_")
    providers = {
        "azure": AzureOpenAIProvider,
        "azure_openai": AzureOpenAIProvider,
        "bedrock": BedrockProvider,
        "aws_bedrock": BedrockProvider,
        "ollama": OllamaProvider,
        "openai": OpenAIProvider,
    }
    if normalized not in providers:
        raise ValueError(f"Unknown provider: {name}")
    return providers[normalized](**kwargs)
